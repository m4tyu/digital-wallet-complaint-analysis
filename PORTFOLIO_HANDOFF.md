# Portfolio Integration Handoff — Digital Wallet Complaint Operations

This handoff packages everything needed to add the **Digital Wallet Complaint Operations Analysis (2024–2025)** project to `matthew-portfolio` (`C:\Users\Lenovo\.gemini\antigravity\scratch\github-projects\matthew-portfolio`).

---

## 1. Ready-to-Paste Prompt for `matthew-portfolio`

Open a chat in `matthew-portfolio` and paste:

> Add the **Digital Wallet Complaint Operations Analysis (2024–2025)** project (slug: `wallet-ops`) to this portfolio using the handoff package at `C:\Users\Lenovo\.gemini\antigravity\scratch\digital-wallet-complaint-analysis\PORTFOLIO_HANDOFF.md`.
>
> Specifically:
> 1. Copy `portfolio-handoff/assets/*` into `public/evidence/wallet-ops/`.
> 2. Copy `portfolio-handoff/wallet-ops.mdx` into `src/content/projects/wallet-ops.mdx`.
> 3. Update `src/data/projects.ts`, `src/data/evidence.json`, `src/app/projects/[slug]/page.tsx`, and `src/components/ProjectVisual.tsx` per the handoff spec.
> 4. Run `npm run build` to verify static generation and MDX compilation.

---

## 2. Staged Files in This Repository

All portfolio-ready files are staged under `portfolio-handoff/`:

| Source (this repo) | Destination (`matthew-portfolio`) | Purpose |
| :--- | :--- | :--- |
| `portfolio-handoff/wallet-ops.mdx` | `src/content/projects/wallet-ops.mdx` | Full case study in `matthew-portfolio` MDX format |
| `portfolio-handoff/assets/executive-overview.png` | `public/evidence/wallet-ops/executive-overview.png` | Clean Power BI executive dashboard screenshot (`1476 × 846`) |
| `portfolio-handoff/assets/wallet_executive_overview.pdf` | `public/evidence/wallet-ops/wallet_executive_overview.pdf` | Native Power BI PDF export |
| `portfolio-handoff/assets/digital_wallet_eda.ipynb` | `public/evidence/wallet-ops/digital_wallet_eda.ipynb` | Executed DuckDB/Python EDA notebook (`23` cells, `0` errors) |

---

## 3. Code Changes for `matthew-portfolio`

### A. `src/data/projects.ts`

Add `"wallet-ops"` to `ProjectSlug`:

```ts
export type ProjectSlug =
  | "olistcore"
  | "dbms-cluster"
  | "chickmate"
  | "paperpit"
  | "iaq-sensor"
  | "wallet-ops";
```

Add the project entry to `projects` (adjust `number` if reordering):

```ts
  {
    slug: "wallet-ops",
    number: "06",
    title: "Digital Wallet Complaint Operations",
    category: "Data analytics & BI",
    description:
      "Prioritizing mobile and digital wallet complaint issues across 23,063 CFPB records using volume, SLA strain, and spike decomposition.",
    status: "Completed",
    type: "Independent portfolio project",
    role: "Problem framing, DuckDB/SQL analysis & Power BI dashboard",
    stack: ["Power BI", "DuckDB", "SQL", "Python", "DAX"],
    takeaway: "23,063 complaints. Two issues drive 53.71% of late responses.",
    evidence: "CFPB public extract · 2024–2025 (snapshot Dec 7, 2026)",
    link: {
      label: "Open EDA notebook (Colab) ↗",
      href: "https://colab.research.google.com/drive/1ZrIz5xitQVeHX7-hDbMGQgxJsyEb4bZJ",
    },
  },
```

> **Note:** If you push `digital-wallet-complaint-analysis` to GitHub later, update `src/app/projects/[slug]/page.tsx` so the `GitHub ↗` link points to that repository URL (similar to `olistcore`).

### B. `src/data/evidence.json`

Add the `"wallet-ops"` key:

```json
  "wallet-ops": [
    {
      "src": "/evidence/wallet-ops/executive-overview.png",
      "width": 1476,
      "height": 846,
      "title": "Executive Overview Dashboard",
      "caption": "Power BI executive overview: 23,063 CFPB mobile/digital wallet complaints (2024–2025), Top 5 companies & issues, 24-month trend, and response outcomes.",
      "alt": "Power BI Digital Wallet Complaint Operations dashboard showing 23,063 published complaints, +190.04% 2025 vs 2024 change, 566 late responses (2.45%), 32.16% leading issue share, 264 companies, Top 5 companies led by Block, Inc. (8,723), January 2025 peak of 3,455 complaints, 97.55% timely response rate, and 89.19% closed with explanation.",
      "inline": true
    }
  ]
```

### C. `src/app/projects/[slug]/page.tsx`

1. Import the MDX file:
   ```tsx
   import WalletOps from "@/content/projects/wallet-ops.mdx";
   ```
2. Add `"wallet-ops": WalletOps` to the `content` map.
3. Optional: If you want the GitHub link to point to a dedicated repo once published, add a slug check alongside `olistcore`.
4. Note on `"Explore screenshots & evidence ↓"`: Because `executive-overview` is marked `"inline": true` in `evidence.json`, `EvidenceGallery` at the bottom will be empty unless you add non-inline figures or include `"wallet-ops"` in the exclusion list (`p.slug !== "dbms-cluster" && p.slug !== "iaq-sensor" && p.slug !== "wallet-ops"`).

### D. `src/components/ProjectVisual.tsx`

Add a branch for `kind === "wallet-ops"` before the fallback `return` (modeled after `iaq-visual`):

```tsx
  if (kind === "wallet-ops")
    return (
      <div className={"project-visual iaq-visual " + (large ? "large" : "")}>
        <div className="visual-top">
          <span>WALLET OPS / CFPB 2024–2025</span>
          <span>POWER BI + DUCKDB</span>
        </div>
        <div className="iaq-visual-content">
          <div>
            <span className="eyebrow">PUBLISHED COMPLAINTS</span>
            <strong>23,063</strong>
            <small>across 264 companies &amp; 9 issues</small>
          </div>
          <div className="iaq-outcomes">
            <span>
              +190.0% <small>2025 YoY</small>
            </span>
            <span>
              97.55% <small>timely</small>
            </span>
            <span>
              566 <small>late</small>
            </span>
          </div>
        </div>
        <div className="data-foot">
          <span>Power BI · DuckDB · SQL · Python</span>
          <span>Independent portfolio project</span>
        </div>
      </div>
    );
```

---

## 4. Verification Checklist (in `matthew-portfolio`)

- [ ] `public/evidence/wallet-ops/executive-overview.png`, `wallet_executive_overview.pdf`, and `digital_wallet_eda.ipynb` exist
- [ ] `src/content/projects/wallet-ops.mdx` compiles cleanly
- [ ] `/projects/wallet-ops` renders with `ProjectVisual`, inline dashboard figure, tables, and download/Colab links
- [ ] `npm run build` succeeds with zero TypeScript or Next.js static-export errors
