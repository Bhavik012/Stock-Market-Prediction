# StockZen — Comprehensive Test Cases

---

## Module 1: Authentication (`/api/auth`)

### 1.1 User Registration (`POST /api/auth/register`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| AUTH-01 | Register with valid details | `{ name: "John", email: "john@test.com", phone: "9876543210", password: "Pass@123" }` | 201 — User created, OTP sent, returns `userId` | |
| AUTH-02 | Register with existing email | Email already in DB | 400 — `"User already exists"` | |
| AUTH-03 | Register with existing phone | Phone already in DB | 400 — `"User already exists"` | |
| AUTH-04 | Register with missing name | `name` field omitted | 400 — Validation error | |
| AUTH-05 | Register with invalid email format | `email: "notanemail"` | 400 — Validation error | |
| AUTH-06 | Register with short password | `password: "123"` (< 6 chars) | 400 — Validation error | |
| AUTH-07 | Register with missing phone | `phone` field omitted | 400 — Validation error (required for non-Google users) | |
| AUTH-08 | Register with empty body | `{}` | 400 — Validation error | |

### 1.2 OTP Verification (`POST /api/auth/verify-otp`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| AUTH-09 | Verify with correct OTP | Valid `userId` + correct `otp` | 200 — Returns JWT token, user marked verified | |
| AUTH-10 | Verify with incorrect OTP | Valid `userId` + wrong `otp` | 400 — `"Invalid OTP"` | |
| AUTH-11 | Verify with expired OTP | OTP older than expiry time | 400 — `"OTP has expired"` | |
| AUTH-12 | Verify with invalid userId | Non-existent `userId` | 404 — `"User not found"` | |
| AUTH-13 | Verify without OTP field | `{ userId: "..." }` | 400 — Validation error | |

### 1.3 Resend OTP (`POST /api/auth/resend-otp`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| AUTH-14 | Resend OTP for valid user | Valid `userId` | 200 — New OTP generated and sent | |
| AUTH-15 | Resend OTP for invalid user | Non-existent `userId` | 404 — `"User not found"` | |

### 1.4 Login (`POST /api/auth/login`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| AUTH-16 | Login with valid credentials | Correct `email` + `password` | 200 — Returns JWT token + user data + subscription info | |
| AUTH-17 | Login with wrong password | Correct `email`, wrong `password` | 400 — `"Invalid credentials"` | |
| AUTH-18 | Login with non-existent email | Unregistered `email` | 400 — `"Invalid credentials"` | |
| AUTH-19 | Login with unverified account | User not yet OTP-verified | 403 — `"Please verify your account"` | |
| AUTH-20 | Login with Google OAuth user (no password) | OAuth user's email + any password | 400 — `"Invalid credentials"` (no password set) | |
| AUTH-21 | Login with empty body | `{}` | 400 — Validation error | |

### 1.5 Google OAuth

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| AUTH-22 | Google OAuth — new user | New Google profile | User created, redirected to frontend with token | |
| AUTH-23 | Google OAuth — existing user (same email) | Google profile with email already in DB | Google ID linked to existing account, login success | |
| AUTH-24 | Google OAuth — returning user | User with Google ID already linked | Login success, redirected with token | |
| AUTH-25 | Google OAuth — failure | Invalid/revoked Google token | Redirected to `/login?error=google_auth_failed` | |

### 1.6 Token Verification (`GET /api/auth/verify-token`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| AUTH-26 | Verify valid token | Valid JWT in `Authorization` header | 200 — `{ valid: true, user: {...} }` | |
| AUTH-27 | Verify expired token | Expired JWT | 401 — `{ valid: false }` | |
| AUTH-28 | Verify malformed token | Random string as token | 401 — `{ valid: false }` | |
| AUTH-29 | No token provided | Missing `Authorization` header | 401 — `"No token, authorization denied"` | |

### 1.7 Get Current User (`GET /api/auth/me`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| AUTH-30 | Get user with valid token | Valid JWT | 200 — User data (excluding password) with subscription status | |
| AUTH-31 | Get user with expired subscription | User whose `subscription.endDate` has passed | 200 — `subscription.isActive` set to `false` | |

---

## Module 2: Stock Data (`/api/stocks`)

### 2.1 Popular Stocks (`GET /api/stocks/popular`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| STK-01 | Fetch popular stocks — normal | No params | 200 — Array of 11 Indian stock objects with price, change, symbol | |
| STK-02 | Fetch popular stocks — partial API failure | Some Yahoo Finance tickers fail | 200 — Returns available stocks (< 11), logs missing symbols | |
| STK-03 | Fetch popular stocks — all APIs down | Both Yahoo Finance and Python API unavailable | 503 — `"Stock data temporarily unavailable"` | |
| STK-04 | Fetch popular stocks — cache hit | Same request within 60 seconds | 200 — Returns cached data without external API calls | |

### 2.2 Search Stocks (`GET /api/stocks/search/:query`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| STK-05 | Search with valid query | `query: "reliance"` | 200 — Array with matching stock `{ symbol, name }` | |
| STK-06 | Search with partial query | `query: "tat"` | 200 — Returns TATAMOTORS and any matching symbols | |
| STK-07 | Search with no results | `query: "zzzzz"` | 200 — Empty array `[]` | |
| STK-08 | Search by company name | `query: "infosys"` | 200 — Returns INFY with its details | |
| STK-09 | Case-insensitive search | `query: "WIPRO"` vs `query: "wipro"` | Both return same results | |

### 2.3 Get Stock by Symbol (`GET /api/stocks/:symbol`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| STK-10 | Fetch valid BSE stock | `symbol: "RELIANCE.BSE"` | 200 — Stock data with `price`, `change`, `changePercent`, `high`, `low` | |
| STK-11 | Fetch with auth token | Valid JWT + valid symbol | 200 — Returns stock data | |
| STK-12 | Fetch without auth token | No JWT in header | 401 — Authorization denied | |
| STK-13 | Fetch invalid symbol | `symbol: "INVALID.BSE"` | 500 or empty data — Error response | |
| STK-14 | BSE to Yahoo Finance ticker mapping | `symbol: "TATAMOTORS.BSE"` | Correctly maps to `TMPV.BO` and fetches data | |
| STK-15 | In-flight deduplication | Two concurrent requests for same symbol | Only one external API call made | |

---

## Module 3: Predictions (`/api/predictions`)

### 3.1 Get Prediction (`GET /api/predictions/:symbol`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| PRED-01 | Valid prediction request | `symbol: "RELIANCE.BSE"` | 200 — `{ symbol, currentPrice, targetPrice, confidence, expectedReturn, factors[], sentimentScore, sentimentLabel }` | |
| PRED-02 | Prediction response structure | Any valid symbol | Response includes all 4 factors: Technical Analysis, News Sentiment, Market Context, AI Model Confidence | |
| PRED-03 | Risk classification — High | `expectedReturn > 5%` | `risk: "High"` | |
| PRED-04 | Risk classification — Medium | `2% < expectedReturn ≤ 5%` | `risk: "Medium"` | |
| PRED-05 | Risk classification — Low | `expectedReturn ≤ 2%` | `risk: "Low"` | |
| PRED-06 | Sentiment label mapping | Various sentiment scores | Correctly returns `"Positive"`, `"Negative"`, or `"Neutral"` | |
| PRED-07 | Python ML API unavailable | Flask server not running | 503 — `"Prediction service unavailable"` with hint to start Python server | |
| PRED-08 | Python API returns error | ML API returns `{ error: "..." }` | 400 — Error message forwarded | |
| PRED-09 | Invalid symbol for ML model | Symbol with no trained model | 500 — Error from ML service | |

---

## Module 4: News (`/api/news`)

### 4.1 Market News (`GET /api/news/market`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| NEWS-01 | Fetch market news — authenticated | Valid JWT | 200 — Array of ≤ 30 news items with `{ id, headline, summary, sentiment, source, datetime, url }` | |
| NEWS-02 | Fetch market news — unauthenticated | No JWT | 401 — Authorization denied | |
| NEWS-03 | Market news — cache hit | Request within 5-minute cache window | 200 — Returns cached data, no Tradient API call | |
| NEWS-04 | Market news — cache expired | Request after 5-minute cache window | 200 — Fresh data from Tradient API | |
| NEWS-05 | Market news — Tradient API down | API timeout or error | 500 — `"Failed to fetch market news"` | |

### 4.2 Company News (`GET /api/news/:symbol`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| NEWS-06 | Company news — valid symbol | `symbol: "RELIANCE.BSE"` | 200 — Array of ≤ 15 news items strictly matching Reliance | |
| NEWS-07 | Company news — symbol with no news | Symbol with no matching articles | 200 — Empty array `[]` | |
| NEWS-08 | Company news — strict filtering | `symbol: "TCS.BSE"` | Only TCS-related articles returned (no Tata Motors or other Tata companies) | |
| NEWS-09 | News item format | Any valid response | Each item has `id`, `headline`, `summary`, `sentiment`, `source`, `datetime`, `url`, `category`, `symbol`, `sector` | |
| NEWS-10 | Company symbol cleaning | `symbol: "TATAMOTORS.BSE"` | Correctly cleaned to `TATAMOTORS`, maps via `COMPANY_SEARCH_MAP` | |

---

## Module 5: Payments (`/api/payments`)

### 5.1 Process Payment (`POST /api/payments/process`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| PAY-01 | Process weekly payment | `{ plan: "weekly", amount: 99, paymentMethod: "card" }` | 200 — `{ success: true, transactionId, subscription: { endDate: +7 days } }` | |
| PAY-02 | Process monthly payment | `{ plan: "monthly", amount: 299 }` | 200 — Subscription endDate is +1 month from now | |
| PAY-03 | Process yearly payment | `{ plan: "yearly", amount: 2999 }` | 200 — Subscription endDate is +1 year from now | |
| PAY-04 | Payment without auth | No JWT | 401 — Authorization denied | |
| PAY-05 | Payment for non-existent user | Valid JWT but user deleted from DB | 404 — `"User not found"` | |
| PAY-06 | User subscription updated | After successful payment | User document in DB has `subscription.isActive: true` | |
| PAY-07 | Subscription record created | After successful payment | New `Subscription` document created with `status: "active"` | |

### 5.2 Verify Payment (`GET /api/payments/verify/:paymentId`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| PAY-08 | Verify existing payment | Valid `transactionId` | 200 — `{ status: "active", verified: true, subscription }` | |
| PAY-09 | Verify non-existent payment | Invalid `transactionId` | 404 — `"Payment not found"` | |

### 5.3 Payment History (`GET /api/payments/history`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| PAY-10 | Get payment history — user with payments | Logged-in user with past subscriptions | 200 — Array of subscription records, sorted newest first | |
| PAY-11 | Get payment history — new user | User with no payments | 200 — Empty array `[]` | |

---

## Module 6: Subscriptions (`/api/subscription`)

### 6.1 Get Subscription (`GET /api/subscription`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| SUB-01 | Get active subscription | User with active, non-expired subscription | 200 — Subscription details with `isActive: true` | |
| SUB-02 | Get expired subscription | User whose `endDate` has passed | 200 — Returns subscription with `isActive: false` (auto-expired) | |
| SUB-03 | No subscription found | User without any subscription | 404 — `"No subscription found"` | |
| SUB-04 | Subscription auto-expiry | Fetching after `endDate` | DB updated: `Subscription.status` → `"expired"`, `user.subscription.isActive` → `false` | |

### 6.2 Create Subscription (`POST /api/subscription`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| SUB-05 | Create weekly subscription | `{ plan: "weekly" }` | 200 — Subscription endDate +7 days, `isActive: true` | |
| SUB-06 | Create monthly subscription | `{ plan: "monthly" }` | 200 — Subscription endDate +1 month | |
| SUB-07 | Create yearly subscription | `{ plan: "yearly" }` | 200 — Subscription endDate +1 year | |
| SUB-08 | Create with invalid plan | `{ plan: "biweekly" }` | 400 — Validation error (not in enum) | |

### 6.3 Cancel Subscription (`POST /api/subscription/cancel`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| SUB-09 | Cancel active subscription | User with `isActive: true` | 200 — `"Subscription cancelled successfully"`, DB status → `"cancelled"` | |
| SUB-10 | Cancel already inactive | User with `isActive: false` | 400 — `"No active subscription to cancel"` | |

---

## Module 7: Admin (`/api/admin`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| ADM-01 | Get all users — admin | Admin JWT | 200 — Array of users (without passwords) | |
| ADM-02 | Get all users — non-admin | Regular user JWT | 403 — `"Access denied. Admin only."` | |
| ADM-03 | Get all subscriptions — admin | Admin JWT | 200 — Array of subscriptions with populated user info | |
| ADM-04 | Get dashboard stats — admin | Admin JWT | 200 — `{ totalUsers, activeSubscriptions, totalRevenue }` | |
| ADM-05 | Get dashboard stats — non-admin | Regular user JWT | 403 — `"Access denied. Admin only."` | |

---

## Module 8: Auth Middleware

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| MID-01 | Valid JWT → pass through | `Authorization: Bearer <valid_token>` | `req.userId` and `req.user` populated, `next()` called | |
| MID-02 | Missing token | No `Authorization` header | 401 — `"No token, authorization denied"` | |
| MID-03 | Invalid/malformed token | `Authorization: Bearer garbage` | 401 — `"Token is not valid"` | |
| MID-04 | Token for deleted user | Valid JWT but user no longer in DB | 401 — `"Token is not valid"` | |
| MID-05 | Subscription middleware — active subscription | User with valid, non-expired subscription | `next()` called | |
| MID-06 | Subscription middleware — no subscription | User without subscription | 403 — `"Premium subscription required"` | |
| MID-07 | Subscription middleware — expired subscription | User with past `endDate` | 403 — `"Your subscription has expired"`, DB auto-updated | |

---

## Module 9: ML Model API (Flask — Port 5001)

### 9.1 Health Check (`GET /health`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| ML-01 | Health check | None | 200 — `{ status: "running", service: "stock-prediction-api" }` | |

### 9.2 Prediction (`GET /predict/:symbol`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| ML-02 | Predict for valid BSE symbol | `symbol: "RELIANCE.BSE"` | 200 — `{ symbol, prediction, current_price, confidence, model_used, sentiment_score, sentiment_label, news_articles_analyzed }` | |
| ML-03 | BSE to BO ticker mapping | `symbol: "TATAMOTORS.BSE"` | Uses `BSE_TO_BO_MAP`, fetches data as `.BO` symbol | |
| ML-04 | Model caching | Second request for same symbol | Model loaded from `MODEL_CACHE`, not disk | |
| ML-05 | Sentiment adjustment applied | Non-zero `sentiment_score` | `adjusted_prediction ≠ raw_prediction` (up to ±0.5% adjustment) | |
| ML-06 | Symbol with no trained model | Symbol not in `model/` directory | 500 — Error response | |
| ML-07 | Yahoo Finance data unavailable | yfinance fetch fails | 500 — Error response | |

### 9.3 Quote (`GET /quote/:symbol`)

| TC ID | Test Case | Input | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| ML-08 | Quote for valid symbol | `symbol: "TCS.BSE"` | 200 — `{ symbol, price, change, changePercent, high, low, open, previousClose, volume }` | |
| ML-09 | Quote with BSE mapping | `symbol: "SBI.BSE"` | Correctly maps to `SBIN.BO`, returns price data | |
| ML-10 | Quote for invalid symbol | `symbol: "INVALID"` | 500 — Error response | |

---

## Module 10: Frontend — UI & Routing

### 10.1 Public Routes

| TC ID | Test Case | Steps | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| UI-01 | Home page loads | Navigate to `/` | HomePage renders with header & footer | |
| UI-02 | Login page loads | Navigate to `/login` | Login form displayed with email/password fields | |
| UI-03 | Register page loads | Navigate to `/register` | Registration form with name, email, phone, password fields | |
| UI-04 | Google OAuth button | Click "Sign in with Google" | Redirects to Google consent screen | |

### 10.2 Protected Routes

| TC ID | Test Case | Steps | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| UI-05 | Dashboard — unauthenticated | Navigate to `/dashboard` without login | Redirected to `/login` | |
| UI-06 | Dashboard — authenticated | Navigate to `/dashboard` with valid session | Dashboard renders with popular stocks list | |
| UI-07 | Company page — unauthenticated | Navigate to `/company/RELIANCE.BSE` without login | Redirected to `/login` | |
| UI-08 | Company page — authenticated | Navigate to `/company/RELIANCE.BSE` with valid session | Company details, chart, and news displayed | |
| UI-09 | Subscription page — protected | Navigate to `/subscription` without login | Redirected to `/login` | |
| UI-10 | Payment page — protected | Navigate to `/payment` without login | Redirected to `/login` | |

### 10.3 Subscription-Required Routes

| TC ID | Test Case | Steps | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| UI-11 | Prediction page — no subscription | Navigate to `/prediction/RELIANCE.BSE` without active subscription | Redirected to `/subscription` | |
| UI-12 | Prediction page — with subscription | Navigate to `/prediction/RELIANCE.BSE` with active subscription | Prediction details displayed with AI factors | |
| UI-13 | Prediction page — unauthenticated | Navigate to `/prediction/RELIANCE.BSE` without login | Redirected to `/login` (checked before subscription) | |

### 10.4 Auth Flow

| TC ID | Test Case | Steps | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| UI-14 | Successful registration flow | Fill form → Submit → Enter OTP → Verify | User registered, redirected to login | |
| UI-15 | Successful login flow | Enter email + password → Submit | JWT stored in localStorage, redirected to Dashboard | |
| UI-16 | Google OAuth success | Click Google sign-in → Approve → Callback | Token received via `/auth-success`, redirected to Dashboard | |
| UI-17 | Logout | Click Logout | localStorage cleared, redirected to Home | |

---

## Module 11: Integration Tests

| TC ID | Test Case | Steps | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| INT-01 | Full registration → login → view stocks | Register → Verify OTP → Login → Load Dashboard | All stocks visible on Dashboard with live prices | |
| INT-02 | Full prediction flow | Login → Subscribe → Pay → View Prediction | Prediction page shows AI analysis with all 4 factors | |
| INT-03 | Backend ↔ ML API integration | Backend calls `/predict/:symbol` on Flask API | Prediction data correctly formatted and returned to frontend | |
| INT-04 | Backend ↔ Yahoo Finance | Backend fetches stock data via Yahoo Finance chart API | Live stock prices properly mapped from BSE to BO tickers | |
| INT-05 | Backend ↔ Tradient News API | Backend fetches news from Tradient API | News correctly cached (5 min) and filtered by company | |
| INT-06 | Subscription expiry check | Subscription expires → User tries to access prediction | User redirected to subscription page | |
| INT-07 | MongoDB connection health | Start backend server | `"MongoDB connected"` logged, health check returns OK | |

---

## Module 12: Non-Functional Tests

| TC ID | Test Case | Steps | Expected Result | Status |
|-------|-----------|-------|-----------------|--------|
| NF-01 | Stock cache (60s TTL) | Fetch stocks → Wait < 60s → Fetch again | Second response served from cache | |
| NF-02 | News cache (5 min TTL) | Fetch news → Wait < 5 min → Fetch again | Second response served from cache | |
| NF-03 | Password hashing | Register new user → Check DB | Password is bcrypt-hashed (12 salt rounds) | |
| NF-04 | JWT expiry | Use token after its TTL | 401 — Token is not valid | |
| NF-05 | CORS configuration | Request from `http://localhost:3000` | Allowed (credentials: true) | |
| NF-06 | CORS — blocked origin | Request from `http://evil.com` | Blocked by CORS policy | |
| NF-07 | In-flight deduplication | Fire 5 concurrent requests for same ticker | Only 1 external API call made | |
| NF-08 | API rate limiting | Many rapid requests to external APIs | Graceful handling — cached/queued responses | |
| NF-09 | Server health endpoint | `GET /api/health` | 200 — `{ status: "OK", message: "Server is running" }` | |
| NF-10 | Finnhub debug endpoint | `GET /api/debug/finnhub` | 200 — Returns AAPL quote data, verifying API key | |

---

**Total Test Cases: 97**

| Module | Count |
|--------|-------|
| Authentication | 31 |
| Stock Data | 15 |
| Predictions | 9 |
| News | 10 |
| Payments | 11 |
| Subscriptions | 10 |
| Admin | 5 |
| Auth Middleware | 7 |
| ML Model API | 10 |
| Frontend UI & Routing | 17 |
| Integration | 7 |
| Non-Functional | 10 |
