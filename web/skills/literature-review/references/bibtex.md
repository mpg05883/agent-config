# BibTeX rules

Write one entry for every paper in the report.

## Entry type follows the status label

| Status | Entry type | Venue field |
|---|---|---|
| Peer-reviewed, conference | `@inproceedings` | `booktitle` |
| Peer-reviewed, journal | `@article` | `journal` |
| Workshop | `@inproceedings` | `booktitle`, naming the workshop |
| Preprint or Unverified | `@misc` | none. Add `note = {Publication status unverified}` for Unverified |

```bibtex
@misc{vaswani2017attention,
  author        = {Vaswani, Ashish and Shazeer, Noam and Parmar, Niki and Uszkoreit, Jakob and Jones, Llion and Gomez, Aidan N. and Kaiser, {\L}ukasz and Polosukhin, Illia},
  title         = {Attention Is All You Need},
  year          = {2017},
  eprint        = {1706.03762},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  url           = {https://arxiv.org/abs/1706.03762}
}
```

This example shows the syntax only. List every author the source lists.

## Fields

- **Key:** first author's last name, year, first title word, lowercase. Add `a`, `b` on a collision.
- **author:** `Last, First and Last, First`.
- **title:** brace acronyms and proper nouns, as in `{BERT}`.
- **eprint:** bare arXiv id without version. Include `eprint`, `archivePrefix` and `primaryClass` whenever an arXiv version exists, in any entry type.
- **url:** the page that was actually read.
- Fill only fields that a source shows. Leave unknown pages, volume or DOI out.
