# Phase 1 testing

## Before testing

1. Create the database with `database/schema.sql`, `database/sample_data.sql` and `database/create_user.sql`.
2. Start all five services (ports 5001 to 5005) and Tomcat (port 8080).
3. Run the whole `medibook-6.postman_collection.json` collection. Every test must pass.

## Browser checklist

Open `http://localhost:8080/medibook-webapp/`.

| # | Step | Expected result |
|---|---|---|
| 1 | Open the home page without signing in | Login page |
| 2 | Open `index.jsp` or `slots?doctor_id=1` without signing in | Login page |
| 3 | Register with no insurance, then with `GOLD` (different emails) | "Account created" on the login page |
| 4 | Register again with the same email | Error page: an account with this email already exists |
| 5 | Register with phone `123` | Error page: phone must be 11 digits and start with 01 |
| 6 | Sign in with a wrong password | Error page: email or password is incorrect |
| 7 | Sign in correctly | Five doctors with room and fee in EGP |
| 8 | Filter by `ENT`, then Reset | Only Dr. Hany Fawzy, and the dropdown still lists every specialty |
| 9 | View available slots for a doctor | Slots grouped under 2026-12-27 and 2026-12-28 |
| 10 | Open `slots?doctor_id=999` | Error page: doctor not found |
| 11 | Press Logout, then open the home page | Login page |

## Service down checks

| # | Stop | Then | Expected result |
|---|---|---|---|
| 1 | Doctor Service | Open the doctor list | "This service is temporarily unavailable, please try again." |
| 2 | Patient Service | Sign in | The same message |
| 3 | Billing Service | Register with `GOLD` | Error page: Billing service is unavailable |
| 4 | Billing Service | Run the Postman folder "Manual - Billing stopped (503)" with the collection variable `billingDown` set to `true` | 503 `SERVICE_UNAVAILABLE` |

From the command line, check 4 is:

```
npx newman run postman/medibook-6.postman_collection.json --folder "Manual - Billing stopped (503)" --env-var billingDown=true
```

Set `billingDown` back to `false` and restart Billing afterwards.

## Database check

```sql
SELECT email, insurance_plan_code, password_hash FROM patients;
```

Every `password_hash` must be a hash (it starts with `scrypt:` or `pbkdf2:`), never the plain password.
