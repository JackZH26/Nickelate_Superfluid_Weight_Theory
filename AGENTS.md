# Research Paper Authorship Rule

For all scientific/research papers, LaTeX files, manuscripts, submission
packages and cover letters, use the following authorship and submission rules
unless explicitly updated.

## Author Information

| Field | Value |
|---|---|
| Name | Jian Zhou |
| Title | Principal Investigator |
| Institution | JZ Institute of Science |
| Address | Hong Kong, China |
| Email | jack@jzis.org |
| ORCID | 0009-0000-3536-9500 |

## Required Author Blocks

Standard LaTeX:

```latex
\author{Jian Zhou}
\thanks{Principal Investigator, JZ Institute of Science, Hong Kong, China.
Email: \texttt{jack@jzis.org}.}
```

IOP/EJP:

```latex
\author{Jian Zhou$^{1}$}
\address{$^{1}$ JZ Institute of Science, Hong Kong, China}
\ead{jack@jzis.org}
```

RevTeX/APS:

```latex
\author{Jian Zhou}
\affiliation{JZ Institute of Science, Hong Kong, China}
\email{jack@jzis.org}
```

Springer/JHEP:

```latex
\author{Jian Zhou}
\affiliation{Principal Investigator, JZ Institute of Science, Hong Kong, China}
\emailAdd{jack@jzis.org}
```

## File Naming Convention

Use:

```text
Zhou_<Full_Paper_Title_With_Underscores>_2026.tex
Zhou_<Full_Paper_Title_With_Underscores>_2026.pdf
```

Start with `Zhou_`, capitalize all title words, use underscores rather than
hyphens, end with `_2026`, and use `.tex` or `.pdf`.

## Prohibited Author Name Variants

Never use `Jack`, `Jack Zhou`, `Wall-E`, `瓦力`, `J. Zhou`, or `Zhou, J.` in
paper author fields. Always use `Jian Zhou`.

## Required Declarations Section

Unless a journal explicitly requires a different format, include before
References:

```latex
\section*{Declarations}

\textbf{Funding}: Not applicable.

\textbf{Conflict of interest}: The author declares no conflict of interest.

\textbf{Data availability}: All data and code supporting this work are available
from the corresponding author upon reasonable request.

\textbf{Ethics approval}: Not applicable.
```

## Cover Letter Signature

Use the signature:

```text
Sincerely,
Jian Zhou
Principal Investigator
JZ Institute of Science, Hong Kong, China
jack@jzis.org
```
