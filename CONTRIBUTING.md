# Contributing to Indonesia Geo

Thank you for contributing to Indonesia Geo.

This project maintains structured administrative reference data for Indonesia.
Accuracy, traceability, and historical integrity are critical.

---

## 🧱 Core Principles

1. Never overwrite historical administrative data.
2. Always document official sources.
3. Preserve traceability of region changes.
4. Follow hierarchical consistency.

---

## 📌 Administrative Region Changes

When a new region is created (pemekaran):

- Do NOT modify or overwrite the existing region.
- Set `end_date` for the old region.
- Create a new region with `effective_date`.
- Use `replaced_by` reference if applicable.
- Document regulation in the source reference field.

---

## 🏛 Required Source Documentation

Every new or updated region must include:

- Official source name
- Institution (e.g., Kemendagri, BPS, KPU)
- Regulation number (if applicable)
- URL reference (if available)
- Source publication date

---

## 🌳 Tree Structure Rules

- Parent region must exist before adding child region.
- Do not manually edit nested set fields (lft, rgt).
- After bulk import, rebuild tree if necessary.

---

## 🔀 Branch Strategy

- Development for ERPNext v16 → `version-16`
- Stable release → `main`

---

## 🧪 Pull Request Guidelines

PRs must include:

- Clear description of change
- Source documentation
- Version impact explanation
- Confirmation that historical data is preserved

Incomplete submissions may be rejected.

---

## 📊 Data Quality Expectations

- Names must follow official government spelling.
- Codes must match authoritative source.
- Dates must use ISO format (YYYY-MM-DD).

---

Thank you for helping build sustainable administrative data infrastructure for Indonesia.