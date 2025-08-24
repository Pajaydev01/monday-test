# 📑 monday.com Boards Documentation — New Structure

This document describes the current monday.com boards based on the latest JSON export. It lists each board’s **purpose**, **columns with configurations**, and **group structures**.

## 🟦 1. Leads

**ID:** `9864023165`  
**URL:** [https://wcr-ensemble.monday.com/boards/9864023165](https://wcr-ensemble.monday.com/boards/9864023165)  
**Description:**  
Captures buyer leads and their interest in properties.

### Columns
| Title | Type | Description / Settings |
|-------|------|-------------------------|
| **Name** | `name` | Default item name column. |
| **Interest** | `board_relation` | Links items to records on another board. |
| **Status** | `status` | Select list to track state or category. |
| **Type** | `status` | Select list to track state or category. |
| **Email** | `email` | Email address field. |
| **Phone** | `phone` | Phone number field. |
| **Creation log** | `creation_log` | System-generated creation metadata. |

### Groups
- **All Buyers**

---

## 🟩 2. Selling Pipeline

**ID:** `9863812944`  
**URL:** [https://wcr-ensemble.monday.com/boards/9863812944](https://wcr-ensemble.monday.com/boards/9863812944)  
**Description:**  
Tracks deals throughout the selling cycle and ties them to properties and contacts.

### Columns
| Title | Type | Description / Settings |
|-------|------|-------------------------|
| **Name** | `name` | Default item name column. |
| **Status** | `status` | Current status of the deal (Negotiating, Inspection, Closed) |
| **Properties** | `board_relation` | Links items to records on another board. |
| **Contacts** | `board_relation` | Links items to records on another board. |
| **Notes** | `long_text` | Additional notes about the deal |
| **Deal Summary** | `long_text` | Automatically generates a concise summary of the deal based on existing column data |

### Groups
- **All Deals**

---

## 🟨 3. Properties

**ID:** `9863812862`  
**URL:** [https://wcr-ensemble.monday.com/boards/9863812862](https://wcr-ensemble.monday.com/boards/9863812862)  
**Description:**  
Catalog of property listings with pricing, status, and related buyers/sellers.

### Columns
| Title | Type | Description / Settings |
|-------|------|-------------------------|
| **Name** | `name` | Default item name column. |
| **Selling Status** | `status` | Current status of the property listing (Draft, Published, Sold) |
| **Seller (Current Owner)** | `board_relation` | Links items to records on another board. |
| **Price** | `numbers` | Listing price of the property |
| **Location** | `location` | Geographical location of the property |
| **Listing Date** | `date` | Date the property was listed |
| **Publish Listing** | `button` | Click action to trigger an automation/integration. |
| **Buyer Matches** | `board_relation` | Links items to records on another board. |
| **Previous Owner (Seller)** | `board_relation` | Links items to records on another board. |
| **New Owner (Buyer)** | `board_relation` | Links items to records on another board. |
| **Selling Pipeline** | `board_relation` | Links items to records on another board. |

### Groups
- **All Proeprties**

---

## 🟪 4. Contacts

**ID:** `9863812859`  
**URL:** [https://wcr-ensemble.monday.com/boards/9863812859](https://wcr-ensemble.monday.com/boards/9863812859)  
**Description:**  
Directory of contacts (sellers, buyers, brokers) and their relationships to deals and properties.

### Columns
| Title | Type | Description / Settings |
|-------|------|-------------------------|
| **Name** | `name` | Default item name column. |
| **Type** | `status` | Select list to track state or category. |
| **Role(s)** | `dropdown` | Multi-select list. |
| **First Name** | `text` | Single-line text. |
| **Last Name** | `text` | Single-line text. |
| **Email** | `email` | Email address of the property seller. |
| **Seller Phone** | `phone` | Contact phone number of the property seller. |
| **Company** | `text` | Single-line text. |
| **Deals** | `board_relation` | Links items to records on another board. |
| **Properties to Sell** | `board_relation` | Links items to records on another board. |
| **Properties to Buy** | `board_relation` | Links items to records on another board. |
| **Properties Sold** | `board_relation` | Links items to records on another board. |
| **Properties Bought** | `board_relation` | Links items to records on another board. |

### Groups
- **All Contacts**

---

## 🔗 Relationships Between Boards

- **Leads** → **Properties** via **Interest** (on *Leads*) and **Buyer Matches** (on *Properties*).

- **Selling Pipeline** ↔ **Properties** via **Properties** (on *Selling Pipeline*) and **Selling Pipeline** (on *Properties*).

- **Selling Pipeline** ↔ **Contacts** via **Contacts** (on *Selling Pipeline*) and **Deals** (on *Contacts*).

- **Contacts** ↔ **Properties** via **Properties to Sell / Buy / Sold / Bought** (on *Contacts*), plus **Seller (Current Owner)**, **Previous Owner (Seller)**, and **New Owner (Buyer)** (on *Properties*).
