| config | FOUND | 95% CI | HANDED_OVER | 95% CI | SURVEYS_KEPT | 95% CI |
|---|---:|---|---:|---|---:|---|
| exa | 0.685 | 0.604–0.760 | 0.619 | 0.531–0.704 | 0.853 | 0.800–0.901 |
| valyu | 0.212 | 0.134–0.296 | 0.327 | 0.244–0.413 | 0.298 | 0.205–0.394 |
| parallel | 0.695 | 0.610–0.777 | 0.576 | 0.494–0.658 | 0.878 | 0.832–0.919 |
| linkup | 0.566 | 0.459–0.665 | 0.511 | 0.416–0.601 | 0.862 | 0.816–0.900 |
| keenable | 0.665 | 0.571–0.756 | 0.656 | 0.565–0.743 | 0.863 | 0.813–0.908 |

| a | b | FOUND diff | 95% CI | verdict |
|---|---|---:|---|---|
| exa | keenable | +0.020 | -0.051–+0.098 | tie |
| exa | linkup | +0.120 | +0.015–+0.227 | exa higher |
| exa | parallel | -0.010 | -0.097–+0.080 | tie |
| exa | valyu | +0.473 | +0.381–+0.566 | exa higher |
| keenable | linkup | +0.100 | -0.007–+0.207 | tie |
| keenable | parallel | -0.030 | -0.095–+0.033 | tie |
| keenable | valyu | +0.453 | +0.347–+0.559 | keenable higher |
| linkup | parallel | -0.130 | -0.227–-0.034 | parallel higher |
| linkup | valyu | +0.353 | +0.245–+0.462 | linkup higher |
| parallel | valyu | +0.483 | +0.393–+0.575 | parallel higher |

<!-- judge_agreement.py -->
| subset | documents | point judgments | agreement | kappa | claude yes | codex yes |
|---|---:|---:|---:|---:|---:|---:|
| found | 169 | 1210 | 0.856 | 0.696 | 514 | 384 |
| handed_over | 108 | 790 | 0.891 | 0.735 | 256 | 194 |
| all | 277 | 2000 | 0.870 | 0.712 | 770 | 578 |

| judge | model | scope | documents | claimed yes | quote verified | quote-match |
|---|---|---|---:|---:|---:|---:|
| claude | claude-opus-5-5 | all | 2770 | 7443 | 7293 | 0.980 |
| claude | claude-opus-5-5 | sample | 277 | 783 | 770 | 0.983 |
| codex | gpt-6.1-terra | sample | 277 | 594 | 578 | 0.973 |
