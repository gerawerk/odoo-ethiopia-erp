# Ethiopian Fleet, Fuel Coupon & Vehicle Logbook Plan (`l10n_et_fleet`)
*Odoo 18.0 Community — Ethiopian Transport & Fuel Accountability*

## 1. Overview
`l10n_et_fleet` extends Odoo `fleet` with Ethiopian vehicle compliance (Bolo / Libre & Third-Party Insurance tracking), sequential Fuel Coupons, and Vehicle Trip Logbooks.

## 2. Milestones
1. **PR 1 — Plan, Scaffold, Vehicle Extensions & Fuel Coupons:** ✅
   - Module manifest (`fleet`, `l10n_et_calendar`), `FUEL/YYYY/` & `TRIP/YYYY/` sequences, security & multi-company `ir.rule`.
   - `fleet.vehicle` Ethiopian plate code, Bolo inspection expiry, and Third-Party Insurance expiry.
   - `et.fuel.coupon` (`draft -> approved -> issued`) with Benzene/Diesel liters, unit price, odometer, and station tracking.
2. **PR 2 — Vehicle Trip Logbook & Fuel Efficiency:** ✅
   - `et.vehicle.trip` (`draft -> done`) with start/end odometer, distance (km), driver, destination, and `km/L` efficiency tracking.
3. **PR 3 — QWeb Fuel/Trip Report, Tests & README Update:** ✅
   - Printable Fuel Coupon & Trip Logbook QWeb PDF, `TransactionCase` unit tests, and `README.md` update.
