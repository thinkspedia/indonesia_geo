# Data Governance – Indonesia Geo

Indonesia Geo is designed as a long-term administrative reference dataset.
Data governance is critical for sustainability and trust.

---

## 🗂 Hierarchical Model

Indonesia
└── Province
    └── Regency / City
        └── District
            └── Village

The system uses a Tree-based (Nested Set) model.

---

## 📅 Region Lifecycle Policy

Each administrative region may have:

- effective_date
- end_date
- replaced_by (optional)
- regulation_reference

### Rules:

1. Regions must never be deleted.
2. Regions must never be overwritten after structural changes.
3. Historical integrity must be preserved.
4. Changes must reference official regulation.

---

## 🏛 Institutional Code Policy

Multiple institutional codes may exist for a single region:

- Kemendagri Code
- BPS Code
- KPU Code
- Postal Code

Codes must include:

- Source name
- Version or regulation reference
- Effective date

---

## 🌍 Geospatial Data Policy

If geospatial data is included:

- Centroid coordinates must be documented.
- Polygon data must include source attribution.
- GeoJSON format preferred.
- License compatibility must be verified.

---

## 🔁 Data Versioning

Data releases should be versioned separately from code.

Example:

- Code version: v16.1.0
- Data snapshot: 2026-Q1

Major administrative changes should increment minor version.

---

## 🔍 Source Priority

When conflicts occur, the following priority applies:

1. Official regulation (UU / Permendagri)
2. Kemendagri official dataset
3. BPS dataset
4. KPU dataset
5. Other verified institutional sources

All conflicts must be documented.

---

## 🛡 Long-Term Sustainability

Indonesia Geo is intended to support:

- ERPNext implementations
- Government-related workflows
- Electoral processes
- Regional analysis
- Logistics and territory management

Accuracy and traceability are more important than speed of update.

---

This governance model ensures Indonesia Geo remains reliable for 10+ years.