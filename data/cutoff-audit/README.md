# Reconciliation of 2026 base statutes on 10 December

The official 2026 annual index through NN 142/2026 contains 81 entries typed as *zakon* in the ordinary gazette series. Of these, 29 are base statutes. Title prefixes identify 51 amending or supplementing acts and one correction. Each base statute was matched against the 935 distinct records in the saved Central Catalogue query using normalized title **and** publication year and issue. Its commencement article was checked against the official publication. The 2026 annual index, dates and scope refer to this snapshot. [Narodne novine index and data access](https://narodne-novine.nn.hr/data_access_hr.aspx) · [Central Catalogue](https://sredisnjikatalogrh.gov.hr/) · [All 29 determinations with links](audit-2026.json)

| 2026 base statutes | Catalogue lists the same publication | Absent from filtered catalogue |
|---|---:|---:|
| At least partly commenced by 10 December under its own clause | 26 | 0 |
| Commences after 10 December | 1 | 2 |

The 26 positive rows pair a checked commencement clause with a government listing. Five have an express staged commencement under the original text. For example, specified provisions on veterinary medicines commence in 2027, in 2029 or upon an EU legal trigger. The date attached to each row records general commencement. The audit makes no article-by-article determination about an exception tied to a separate event. [Veterinary medicines, article 142](https://narodne-novine.nn.hr/eli/sluzbeni/2026/69/831)

The machinery implementation law starts on 20 January 2027 despite appearing in the filtered government result. The two base statutes absent from that result also start later: the 2026 hospitality act generally starts on 1 January 2027, and the 2026 delegation act starts on 15 December 2026. Each of the latter two links repeal of the older statute to the new act’s commencement. The earlier hospitality and delegation entries therefore survive these particular repeal clauses on the cutoff date. [Machinery, article 30](https://narodne-novine.nn.hr/eli/sluzbeni/2026/128/1515) · [Hospitality, articles 91–92](https://narodne-novine.nn.hr/eli/sluzbeni/2026/142/1782) · [Delegation, articles 5–6](https://narodne-novine.nn.hr/eli/sluzbeni/2026/142/1783)

Four older statutes in the same government result were expressly repealed by 2026 replacements. The exception records identify their exact register IDs, dates, gazette publications, commencement articles and repeal articles. Saving provisions can still govern earlier facts or pending cases. [Five verified catalogue exclusions](exceptions.json)

The comparison covers base statutes published during 2026 in the ordinary gazette. It leaves earlier unmatched statutes, pre-independence instruments, treaty-series entries and case-specific transitional rules for separate work. An established commencement date alone cannot exclude a later repeal.

## Reproduce

The [amending-publication audit](amendments-2026.json) covers the other 52 ordinary-series rows labelled *zakon* in 2026. Forty-four of the 51 amending statutes had reached general commencement by 10 December; seven had a later general start. Twelve commencement clauses contain provision-specific exceptions. The remaining publication is a correction. The six amending statutes in NN 142/2026 all have general commencement after the cutoff.

```sh
python data/cutoff-audit/audit_changes.py --archive PATH_TO_CROATIAN_AMENDMENT_SOURCES_ZIP --check
```

From the project directory, point to the 2026 tab-separated gazette export, the ten cached government status result pages and the shared gazette cache. Use `--fetch` to retrieve missing gazette files. The check compares the source passages with the reviewed SHA-256 values. The maritime FuelEU statute uses page 4 of the official PDF because its HTML displayed an error; its entry pins the reviewed PDF bytes. [FuelEU, article 18](https://narodne-novine.nn.hr/eli/sluzbeni/2026/77/900/pdf)

```sh
python data/cutoff-audit/audit_2026.py --annual PATH_TO_2026_CSV --register PATH_TO_REGISTER_PAGES --cache PATH_TO_GAZETTE_CACHE --check
```
