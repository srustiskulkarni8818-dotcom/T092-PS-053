# Engineering Decision Log

**Project ID:** T092-PS-053

**Project:** Marketplace Seller Rating and Penalty Engine with Performance Tiers

**Team Members:**
- Srusti Suresh Kulkarni — 1AT24CG085
- Syed Afrid — 1AT24CG086

## Development Decisions

| ID | Engineering Decision | Reason |
|---|---|---|
| D01 | Selected Python for implementation. | Provides readable code and convenient data processing. |
| D02 | Used CSV files for input and output. | Maintains compatibility with the supplied dataset. |
| D03 | Divided the application into separate modules. | Improves maintainability and testing. |
| D04 | Used unique order IDs to detect duplicate records. | Prevents duplicate processing. |
| D05 | Rejected orders with invalid shipment sequences. | Maintains data integrity. |
| D06 | Ignored ratings outside the valid 1–5 range. | Prevents invalid ratings from affecting seller performance. |
| D07 | Used trailing four-week and eight-week metric windows. | Implements the specified performance evaluation periods. |
| D08 | Applied weekend grace when evaluating late shipments. | Supports the shipment timing business rule. |
| D09 | Used Decimal arithmetic for penalty calculations. | Reduces monetary rounding errors. |
| D10 | Applied weekly penalty caps based on seller GMV. | Prevents penalties from exceeding the prescribed limits. |
| D11 | Limited tier upgrades to one level per review. | Ensures gradual performance-based promotion. |
| D12 | Implemented explicit seller state transitions. | Prevents invalid lifecycle changes. |
| D13 | Used courier evidence when processing appeals. | Supports evidence-based penalty reversals. |
| D14 | Applied doubled penalties during probation. | Implements the specified probation conditions. |
| D15 | Used pytest for automated testing. | Supports repeatable business-rule validation. |
| D16 | Used GitHub for version control. | Maintains development history and supports collaboration. |
| D17 | Grouped ordinary weekly penalties by input-file week. | Selected to address the sample penalty scenario; requires final validation against the business rules. |
| D18 | Removed repeated scorecard file writes. | Avoids unnecessary file operations. |

## Conclusion

The implementation prioritizes modularity, data integrity, deterministic processing, maintainability and business-rule compliance. Automated tests and sample-data execution are used to validate the system.