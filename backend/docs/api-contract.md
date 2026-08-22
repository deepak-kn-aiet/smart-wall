# Smart Building Painting Cost Estimator — API Contract Specification

This document provides a frontend-facing specification of all backend REST endpoints for the **Smart Building Painting Cost Estimator**.

---

## 1. Global Conventions

### Base URL & Versioning
All business endpoints are versioned under:
```text
/api/v1
```

### Authentication Header
Protected endpoints require a standard Bearer JWT header:
```http
Authorization: Bearer <access_token>
```

### Response Formats
- Success responses return JSON objects or JSON arrays.
- Financial numbers are serialized safely as String/Decimal values (e.g. `"58067.80"`).
- Datetimes are ISO-8601 formatted strings (e.g. `"2026-08-12T10:30:00+05:30"`).

### Standard Error Format
```json
{
  "detail": "Human-readable error explanation message"
}
```

### Common HTTP Status Codes
- `200 OK`: Successful retrieval or update.
- `201 Created`: Successful creation of a new entity.
- `204 No Content`: Successful deletion.
- `400 Bad Request`: Invalid calculation parameters or business validation error.
- `401 Unauthorized`: Missing or expired Bearer token.
- `404 Not Found`: Resource does not exist or does not belong to the user.
- `409 Conflict`: Conflict e.g. duplicate quotation or estimate number.
- `422 Unprocessable Entity`: Schema validation error (e.g. invalid date range).
- `500 Internal Server Error`: Server exception (error details masked in production).

### Pagination Contract
Paginated list endpoints return:
```json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 45,
  "pages": 3
}
```

---

## 2. Authentication API (`/api/v1/auth`)

### `POST /api/v1/auth/register`
- **Auth**: Public
- **Body**:
  ```json
  {
    "name": "Jane Doe",
    "email": "jane@example.com",
    "password": "Password123!"
  }
  ```
- **Response** `201 Created`:
  ```json
  {
    "id": "uuid",
    "name": "Jane Doe",
    "email": "jane@example.com",
    "created_at": "2026-08-12T10:00:00Z"
  }
  ```

### `POST /api/v1/auth/login`
- **Auth**: Public
- **Body**:
  ```json
  {
    "email": "jane@example.com",
    "password": "Password123!"
  }
  ```
- **Response** `200 OK`:
  ```json
  {
    "access_token": "eyJhbGciOi...",
    "token_type": "bearer"
  }
  ```

### `GET /api/v1/auth/me`
- **Auth**: Required
- **Response** `200 OK`: User profile object.

---

## 3. Customer Management API (`/api/v1/customers`)

- `POST /api/v1/customers`: Create customer (`name`, `email`, `phone`, `address`).
- `GET /api/v1/customers`: Paginated list of user's customers (`page`, `limit`, `search`).
- `GET /api/v1/customers/{id}`: Get customer by ID.
- `PATCH /api/v1/customers/{id}`: Partial update customer details.
- `DELETE /api/v1/customers/{id}`: Delete customer.

---

## 4. Building & Room Management API (`/api/v1/buildings`)

- `POST /api/v1/buildings`: Create building (`customer_id`, `name`, `building_type`, `number_of_floors`, `address`).
- `GET /api/v1/buildings`: Paginated list of user's buildings (`customer_id`, `page`, `limit`).
- `GET /api/v1/buildings/{id}`: Get building details.
- `PATCH /api/v1/buildings/{id}`: Update building.
- `DELETE /api/v1/buildings/{id}`: Delete building.
- `GET /api/v1/buildings/{id}/area-summary`: Get total paintable surface area breakdown across all rooms.
- `POST /api/v1/buildings/{building_id}/rooms`: Add room to building (`name`, `length`, `width`, `height`, `openings_area_sqft`).
- `GET /api/v1/buildings/{building_id}/rooms`: List rooms for building.
- `GET /api/v1/rooms/{id}`: Get room details.
- `PATCH /api/v1/rooms/{id}`: Update room dimensions.
- `DELETE /api/v1/rooms/{id}`: Remove room.

---

## 5. Catalogs API (`/api/v1`)

- `GET /api/v1/paint-brands`: List paint brands.
- `GET /api/v1/paints`: List paint products (`brand_id`, `paint_type`, `finish`).
- `GET /api/v1/materials`: List material catalog items.
- `GET /api/v1/labour-roles`: List labour roles.
- `GET /api/v1/labour-work-types`: List labour work types.
- `GET /api/v1/labour-rates`: List labour rates catalog.

---

## 6. Estimate Calculation API (`/api/v1/estimates`)

- `POST /api/v1/estimates`: Create draft estimate (`customer_id`, `building_id`, `title`, `notes`).
- `GET /api/v1/estimates`: List estimates (`customer_id`, `status`, `page`, `limit`).
- `GET /api/v1/estimates/{id}`: Get estimate detail.
- `PATCH /api/v1/estimates/{id}`: Update estimate title/notes/discount/tax.
- `DELETE /api/v1/estimates/{id}`: Delete draft estimate.
- `POST /api/v1/estimates/{id}/paint-calculation`: Compute paint quantity & pack recommendations.
- `POST /api/v1/estimates/{id}/material-calculation`: Compute material consumption & costs.
- `POST /api/v1/estimates/{id}/labour-calculation`: Compute labour quantity & costs.
- `POST /api/v1/estimates/{id}/calculate`: Compute full estimate calculation (paint + materials + labour + discount + tax).
- `GET /api/v1/estimates/{id}/calculation`: Retrieve current estimate calculation results.
- `POST /api/v1/estimates/{id}/finalize`: Finalize estimate snapshot (locks estimate from further editing).

---

## 7. Quotation Domain API (`/api/v1/quotations`)

### Create Quotation
- `POST /api/v1/quotations`
- **Body**: `{"estimate_id": "uuid", "valid_until": "2026-09-12", "notes": "..."}`
- **Requirement**: Estimate must be `FINALIZED`.

### List / Detail
- `GET /api/v1/quotations`: List user quotations.
- `GET /api/v1/quotations/{id}`: Get quotation snapshot.
- `GET /api/v1/quotations/number/{quotation_number}`: Get quotation by number.

### Workflow Status Actions
- `POST /api/v1/quotations/{id}/issue`: Transition `DRAFT` -> `ISSUED`.
- `POST /api/v1/quotations/{id}/accept`: Transition `ISSUED` -> `ACCEPTED`.
- `POST /api/v1/quotations/{id}/reject`: Transition `ISSUED` -> `REJECTED` (optional body `{"reason": "..."}`).
- `POST /api/v1/quotations/{id}/cancel`: Transition `DRAFT`/`ISSUED` -> `CANCELLED` (optional body `{"reason": "..."}`).
- `POST /api/v1/quotations/{id}/expire`: Transition `ISSUED` -> `EXPIRED` (if `valid_until` date has passed).

### Revision Management
- `POST /api/v1/quotations/{id}/revise`: Create new revision based on a new finalized estimate (`{"estimate_id": "uuid"}`).
- `GET /api/v1/quotations/{id}/revisions`: Get all revisions in the quotation chain.

### PDF Generation
- `GET /api/v1/quotations/{id}/pdf`
- **Response**: `200 OK`, `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="quotation_{number}.pdf"`

### Quotation History
- `GET /api/v1/quotations/history`: Paginated history list (`page`, `page_size`, `search`, `status`, `customer_id`, `created_from`, `created_to`, `min_amount`, `max_amount`, `latest_only`, `sort_by`, `sort_order`).
- `GET /api/v1/quotations/{id}/history`: Detailed status timeline of events for quotation.
