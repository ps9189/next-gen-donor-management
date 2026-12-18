
# LifeLink – Testing Documentation

## Testing Objective

Verify the functionality, reliability and basic security
of the LifeLink application.

## Testing Tools

- Python unittest
- Flask Test Client
- Manual browser testing
- Configuration security audit
- pip-audit

## Automated Testing

Run:

```bash
python tests/test_system.py
```

The automated test suite contains 25 planned checks.

## Functional Test Cases

| ID | Test Case | Expected Result |
|----|-----------|-----------------|
| TC01 | Homepage | Page loads |
| TC02 | Registration | Account created |
| TC03 | Duplicate email | Registration rejected |
| TC04 | Valid login | Dashboard opens |
| TC05 | Invalid login | Error displayed |
| TC06 | Profile update | Details saved |
| TC07 | Donor availability | Status updated |
| TC08 | Blood request | Request created |
| TC09 | Cancel request | Status updated |
| TC10 | Donor matching | Matching donors displayed |
| TC11 | Admin login | Admin dashboard opens |
| TC12 | Unauthorized admin access | Access denied |
| TC13 | Analytics | Charts displayed |
| TC14 | ML prediction | Prediction generated |
| TC15 | Chatbot | Response displayed |
| TC16 | Logout | Session terminated |
| TC17 | Mobile layout | Responsive interface |
| TC18 | Invalid URL | 404 response |

## Security Testing

Run:

```bash
python security_check.py
```

Dependency vulnerability check:

```bash
python -m pip_audit
```

## Test Results

Actual results must be recorded after executing
the tests in the local development environment.

| Category | Status |
|----------|--------|
| Automated testing | Pending verification |
| Manual testing | Pending verification |
| Security checks | Pending verification |
| Dependency audit | Pending verification |

## Limitations

Passing the implemented tests does not guarantee
production-level reliability or security.

The application is intended for academic demonstration
using fictional information only.
