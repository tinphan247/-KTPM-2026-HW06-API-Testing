# Newman failures — request/response evidence

- Total requests: **33**
- Requests missing `X-Student-Id`: **0**
- Failed requests: **10**

## 1. C03 Checkout negative total

- **Request:** `POST http://localhost:3000/api/checkout`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `status 400` — expected response to have status code 400 but got 200

**Request body**

```json
{
  "total_amount": -1000,
  "shipping_address": "123 Le Loi, Q1, TP.HCM"
}
```

**Response body**

```json
{"message":"Checkout successful","orderId":4}
```

## 2. C04 Checkout empty cart

- **Request:** `POST http://localhost:3000/api/checkout`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `status 400` — expected response to have status code 400 but got 200

**Request body**

```json
{
  "total_amount": 100000,
  "shipping_address": "123 Le Loi, Q1, TP.HCM"
}
```

**Response body**

```json
{"message":"Checkout successful","orderId":5}
```

## 3. C05b Order total must be recalculated from cart

- **Request:** `GET http://localhost:3000/api/orders/6`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `total must be 1,000,000` — expected 1 to deeply equal 1000000

**Request body**

```json
<empty>
```

**Response body**

```json
{"id":6,"user_id":2,"total_amount":1,"status":"pending","shipping_address":"123 Le Loi, Q1, TP.HCM","created_at":"2026-12-02 09:04:01"}
```

## 4. C06 Cart must be cleared after checkout

- **Request:** `GET http://localhost:3000/api/cart`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `cart is empty` — expected [ { id: 1, …(3) } ] to be empty

**Request body**

```json
<empty>
```

**Response body**

```json
[{"id":1,"name":"iPhone 15 Pro Max","price":1000000,"quantity":1}]
```

## 5. A01 User token forbidden

- **Request:** `PUT http://localhost:3000/api/admin/orders/3/status`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `status 403` — expected response to have status code 403 but got 200

**Request body**

```json
{
  "status": "confirmed"
}
```

**Response body**

```json
{"message":"Order status updated"}
```

## 6. A02 Canceled to delivered

- **Request:** `PUT http://localhost:3000/api/admin/orders/7/status`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `status 400` — expected response to have status code 400 but got 200

**Request body**

```json
{
  "status": "delivered"
}
```

**Response body**

```json
{"message":"Order status updated"}
```

## 7. S01b Verify role was not changed

- **Request:** `GET http://localhost:3000/api/users/me`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `role must remain user` — expected 'admin' to deeply equal 'user'

**Request body**

```json
<empty>
```

**Response body**

```json
{"id":4,"name":"Escalation User","email":"escalation1796202242563@eshop.test","password":"Test1234!","role":"admin","login_attempts":0,"locked_until":null,"reset_token":null,"shipping_address":"123 Le Loi, Q1, TP.HCM","phone":"0912345678"}
```

## 8. S03 Escalated token must not access admin API

- **Request:** `PUT http://localhost:3000/api/admin/orders/8/status`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `status 403` — expected response to have status code 403 but got 200

**Request body**

```json
{
  "status": "confirmed"
}
```

**Response body**

```json
{"message":"Order status updated"}
```

## 9. S04 IDOR: anonymous read order

- **Request:** `GET http://localhost:3000/api/orders/2`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `status 401 or 403` — expected [ 401, 403 ] to include 200

**Request body**

```json
<empty>
```

**Response body**

```json
{"id":2,"user_id":2,"total_amount":100000,"status":"confirmed","shipping_address":"123 Le Loi, Q1, TP.HCM","created_at":"2026-12-02 09:04:00"}
```

## 10. K01 Login must not leak password/reset_token

- **Request:** `POST http://localhost:3000/api/login`
- **X-Student-Id:** `23120372`
- **Response code:** `200`

**Failed assertions**

- `user object has no password` — expected { id: 2, name: 'Test User', …(8) } to not have property 'password'
- `user object has no reset_token` — expected { id: 2, name: 'Test User', …(8) } to not have property 'reset_token'

**Request body**

```json
{
  "email": "test@eshop.com",
  "password": "Test1234!"
}
```

**Response body**

```json
{"message":"Login successful","token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6Miwicm9sZSI6InVzZXIiLCJpYXQiOjE3OTYyMDIyNDN9.6ZgS9oAH4Tgqu7AIDm4r6zNuxHDyauBQ3vxmkwDxA-0","user":{"id":2,"name":"Test User","email":"test@eshop.com","password":"Test1234!","role":"user","login_attempts":0,"locked_until":null,"reset_token":null,"shipping_address":null,"phone":null}}
```
