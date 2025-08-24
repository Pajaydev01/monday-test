
# monday.com Developer Automation Test — Final Instructions & Guidance

> **Purpose:** Assess your ability to design, implement, and test **custom monday.com automations** using the GraphQL API, webhooks, and structured data models. You will work on a real-world Real Estate workflow across multiple boards (Contacts, Properties, Leads, Selling Pipeline).

---

## What You Get

- **Project skeleton** (FastAPI): `src/app` (routers), `src/monday/client.py` (GraphQL client), `proj_utils/` (helpers), `tests/` (minimal tests).  
- **Docker tooling**: `Dockerfile`, `docker-compose.yml` → runs the API at `http://localhost:8080`.  
- **Board reference**: `monday_boards_documentation.md` with **IDs, columns, and groups** to help you build *fixed* board/column/group models.  
- **Example env**: `.env.example` → duplicate as `.env`, insert your token/IDs.

> The starter has **`/webhooks/new-inquiry`** implemented as a scaffold only. You will complete it and add additional endpoints per tasks below.

---

## Access & Setup

1. **Get API Token**: Create a personal API token in monday.com (**Admin → Developers → API**). Never commit secrets.  
2. **Enable Developer Mode** in monday.com to reveal `column_id` and other metadata in the UI.  
3. **GraphQL Playground**: Explore queries/mutations at <https://monday.com/developers/v2/try-it-yourself>.  
4. **Configure Environment**  
   - Copy `.env.example` to `.env` and set:
     - `MONDAY_API_KEY` — your token
     - `MONDAY_API_URL` — default `https://api.monday.com/v2`
     - Any **board/column IDs** you need for Tasks (see `monday_boards_documentation.md`)
5. **Run Locally**
   ```bash
   docker compose up --build
   # API → http://localhost:8080/health (should return {{ "status": "ok" }})
   ```
6. **Run Tests**
   ```bash
   pytest -q
   ```

---

## Solution Context (Real Estate)

This solution manages **Listings (Properties)**, **Contacts**, **Leads**, and a **Selling Pipeline (Deals)**. Boards are connected via board relations. Typical flows:
- A **Property** is listed and becomes *Listed (Active)*.
- A **Lead** arrives from a listing site and should be upserted/qualified.
- A **Deal** is created/updated to track the sale.

Refer to `monday_boards_documentation.md` for **IDs**, **columns (type + semantics)**, and **groups** so you can bind your models and reduce hard-coded strings.

---

## Conventions You Must Follow

- **Fixed Models for Board/Columns/Groups**: Create data classes that represent these *fixed* entities (board_id, kind, groups, columns). These act as **constants** and are stable across runs.  
- **Mutable Models for Items**: Item values are **not fixed** (they depend on runtime), so model them separately.  
- **Single Source of Truth**: Expose a `mapping.py` or `config.py` module that centralizes board/column IDs. Your handlers should import from there—not use raw IDs inline.
- **Type Safety**: Prefer **Pydantic models** for request/response payloads and validation.  
- **Error Handling**: Always return structured JSON with `ok`, `errors: []`, and a short `summary` string. Also **notify** the triggering user on validation failure.

---

## Tasks Overview

You will complete **six** tasks. Each task lists **What to build**, **How to test**, and **Done when** acceptance criteria.

### Task 1 — Board & Schema Models

**What to build**
- Query each board to capture:
  - `workspace_id`, `board_id`, `kind`, `subscribers`, `owners`, `groups`
  - **Columns**: `id`, `type`, `title`
- Implement **data classes** for:
  - `BoardMeta` (fixed)  
  - `BoardGroup` (fixed)  
  - `BoardColumn` (fixed)  
  - `Item` + `ItemColumnValue` (dynamic)

**Implementation hints**
- Put models under `src/monday/models.py`.  
- Provide a loader that fetches live board metadata and writes a **snapshot** JSON (e.g., `runtime/boards_snapshot.json`) for your reference.  
- Expose helpers for common lookups: `get_board_id("Properties")`, `get_column_id("Contacts", "Email")`, etc.

**How to test**
- A simple `pytest` test should call your loader and assert keys exist for all four boards.  
- Add a CLI/script target (e.g., `python -m src.monday.dump_boards`).

**Done when**
- Models cover **all** boards listed in `monday_boards_documentation.md` with correct IDs and columns.  
- No raw IDs are left in handlers; they import from mapping/models.

---

### Task 2 — Monday Client: `send_notification()`

**What to build**
- Add a function to `src/monday/client.py`:
  - `send_notification(user_id: int, text: str, target_id: int | None = None)`
  - Implement via GraphQL **`create_notification`** mutation targeted at the user who triggered an event (optionally attach an item/board context using `target_id` if you prefer).

**Implementation hints**
- Mirror the existing `_post()` pattern, reuse auth headers.  
- Consider a companion util: `notify_and_log(user_id, errors: list[str])` used by validators.

**How to test**
- Unit-test by stubbing `_post` to assert the correct mutation and variables are sent.  
- (Optional) Live test with your token to verify a notification appears in monday.com.

**Done when**
- Other tasks can import and call `send_notification()` consistently.

---

### Task 3 — Webhooks & `challenge` Decorator

**What to build**
- Implement a decorator `@monday_challenge_guard` applied to **all** webhook handlers.  
- If the incoming payload contains a monday **`challenge`** value, immediately `return JSONResponse({{"challenge": challenge}})` with **200**.

**Implementation hints**
- Put the decorator in `src/app/webhooks.py`.  
- Apply it to your routes:  
  ```python
  @router.post("/webhooks/publish-listing")
  @monday_challenge_guard
  async def publish_listing(...):
      ...
  ```

**How to test**
- POST `{{"challenge":"abc"}}` to any webhook → must echo `{{"challenge":"abc"}}` and **not** execute the rest of the handler.

**Done when**
- All webhook endpoints handle monday’s verification flow without side effects.

---

### Task 4 — `/webhooks/publish-listing` (Properties Board)

**Trigger in monday.com**: Create a **board webhook** on **Properties**: *“When column (Publish Listing) changes”* → call your endpoint.

**Validation (Fail-fast)**
1. **Required values**
   - **Seller (Current Owner)** connect-board column: **exactly one** linked item.
   - **Price**: has value.
   - **Location**: has value.
2. **Allowance**
   - **Selling Status** must be one of: `In Preparation`, `Withdrawn / Off Market`.

On validation failure:
- **Send notification** to `event.userId` with a bullet list of errors.  
- Return `200` with `ok: false`, `errors` filled.

**Updates on success**
- **Properties** board:
  - Set **Selling Status** → `Listed (Active)`
  - Set **Listing Date** → `now` (include time)
- **Contacts** board (derive contact item from the connected **Seller (Current Owner)** on the Property):
  - Read current **Role(s)** dropdown labels → list of strings
  - If missing, append `"Seller Client (Active)"`
  - Update **Role(s)** with the new list

**Done when**
- End-to-end works with a real webhook and leaves the boards in the expected state.  
- Handler is idempotent (replays don’t corrupt data).

---

### Task 5 — `/webhooks/new-inquiry` (Lead Upsert)

**What to build**
- Complete the existing `POST /webhooks/new-inquiry` handler to accept JSON from listing websites and **create or update** a Lead.

**Data model & validation (Pydantic)**
```python
class Inquiry(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str | None = None
    type: Literal["Investor", "Agent", "Direct"] = "Direct"
    property_id: int
```

**Workflow**
1. **Fetch context** efficiently (use the pre-made `items_fields` query in the scaffold for nested fetch).  
2. **De-dup via `items_page()`** (Contacts **and** Leads): search by email using the proper rule for the **Email** column.  
3. **Upsert**:
   - If **Lead** exists → update relevant columns and connect to **Property**.  
   - Else → create **Lead** item, set columns, and connect to **Property**.
4. **Notify** the actor (or a default user) summarizing the action.

**Notes**
- The client already includes `items_page()`—extend it if you need additional column filters.  
- Use **multiple column values** mutation where appropriate.

**Done when**
- Posting a realistic payload produces a new (or updated) Lead, correctly linked to the Property, with clean validation errors on bad input.

**New Inquiry Flow**
please see new-inquiry-workflow.pdf

### Task 6 — `/webhooks/qualify-lead` (Leads Board)

**Trigger in monday.com**: Webhook on **Leads**: *“When Status changes to **Qualified**”*.

**What to build**
- Implement `POST /webhooks/qualify-lead` that:
  1. Uses `items_page()` to find **Contacts** with `Email ANY_OF lead.email`.
  2. If **no contact**: create new **Contact** with required columns.
  3. Create a **Deal** in **Selling Pipeline** and connect appropriate board relations (Contacts, Properties).
  4. If contact exists, update **Role(s)** where needed, then create Deal and set two-way relations via the Deal item.

**Qualify Lead Flow**
```
please see /monday-test/publish-listing-workflow.pdf
```

**Done when**
- Lead qualification creates/links a Deal correctly **with two-way connections** (setting relations on the Deal is enough).  
- Re-qualifying doesn’t duplicate Contacts; Deal creation is idempotent per lead+property pair (document your chosen idempotency key or guard).

---

## Testing, Logs & Observability

- Prefer **dry-run** toggles in handlers (`?dry_run=1`) to log intended mutations without writing.  
- Use structured logs with a correlation id (request id) and event `itemId`.  
- Add happy-path and validation-path tests for each handler.  
- Provide **cURL examples** (in README or as comments in tests) for each endpoint.

---

## Deliverables

- Code changes in a feature branch or zipped project.  
- This **instruction document** and any additional diagrams (Mermaid in Markdown is fine).  
- A short **README updates** section describing how to run and how to configure the webhooks in monday.com UI.  
- **Checklist** below filled out.

### Submission Checklist

- [ ] `.env` configured locally (no secrets committed).  
- [ ] Board/column/group **models** created; IDs centralized.  
- [ ] `send_notification()` implemented and used.  
- [ ] `@monday_challenge_guard` decorator applied to all webhooks.  
- [ ] `/webhooks/publish-listing` implemented with validations + updates.  
- [ ] `/webhooks/new-inquiry` completed with upsert logic.  
- [ ] `/webhooks/qualify-lead` implemented with items_page email match.  
- [ ] Tests added/updated; `pytest -q` passes.  
- [ ] cURL examples documented.

---

## Evaluation Rubric (What We Look For)

- **Correctness**: Mutations do exactly what the tasks specify, with idempotency where relevant.  
- **API Discipline**: Efficient GraphQL (batched fields, minimal over-fetch).  
- **Code Quality**: Clear separation (client, models, handlers), typing, and tests.  
- **DX**: Simple setup, clear logs, helpful errors.  
- **Resilience**: Graceful handling of retries and monday webhook replays.

---

## Appendix — Useful GraphQL Sketches (non-binding)

> Treat these as **sketches**; use exact column IDs from your mapping.

```graphql
# Query: minimal me()
query {{ me {{ id name }} }}

# Mutation: change multiple values
mutation($item:Int!, $board:Int!, $values: JSON!) {{
  change_multiple_column_values(item_id:$item, board_id:$board, column_values:$values) {{ id }}
}}

# Mutation: create notification
mutation($user:Int!, $text:String!) {{
  create_notification(user_id:$user, text:$text, target_id: null, target_type: in_app) {{
    id
  }}
}}
```
