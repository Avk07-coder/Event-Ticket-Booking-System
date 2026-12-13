# Test Report — Event Ticket Booking System

**Date run:** _Fill in after running the suite_  
**Python version:** _Fill in_  
**Command:** `pytest -v`

## Results

Paste the complete, unedited terminal output from your actual test run into `test-report.txt`.

| Test area | Expected behavior |
|---|---|
| Registration and login | User can register and receive a JWT on valid login |
| Duplicate email | API rejects an existing email |
| Admin authorization | Customer cannot create an event |
| Unique event code | Duplicate code is rejected |
| Booking | Valid booking records total and reduces available seats |
| Inventory validation | Overbooking is rejected without changing seats |
| Cancellation | Owner can cancel before start and seats are restored |
| Duplicate cancellation | A cancelled booking cannot be cancelled again |
| Ownership | Another user cannot cancel the booking |
| Search | Search filters return matching upcoming events |

Do not mark results as passed until you have run the tests.
