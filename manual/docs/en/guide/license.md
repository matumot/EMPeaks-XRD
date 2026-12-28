---
title: "License, citation, and data handling"
description: "The EMPeaks-XRD license (BSD-3-Clause), its relation to upstream EMPeaks, how to cite it in publications, and data handling."
---

# 14. License, citation, and data handling

## License

EMPeaks-XRD uses the same **BSD-3-Clause** license as EMPeaks.

- The copyright notices of EMPeaks itself (© National Institute of Advanced Industrial Science and Technology (AIST), © Yasunobu Ando, Institute of Science Tokyo) and the license text are kept unchanged in `LICENSE` at the repository root.
- What this fork adds (`EMPeaks/XRD/`, the `xrd` entry point in `cli/main.py`, the manual, and the workflows) is also BSD-3-Clause.

## This is an unofficial fork

- EMPeaks-XRD is an **unofficial fork** of upstream [yasunobu-ando/EMPeaks](https://github.com/yasunobu-ando/EMPeaks). It is not made, guaranteed, or endorsed by the upstream authors or their institutions.
- To avoid confusion with upstream, the distribution name (`empeaks-xrd`), the repository name (`EMPeaks-XRD`), and the version (such as `3.0.0+xrd.1`) differ from upstream.
- Please report bugs and questions about this fork to [the Issues of this repository](https://github.com/matumot/EMPeaks-XRD/issues), not to upstream.
- If the XRD extension is merged into upstream, please use upstream.

## Citation

When you publish results obtained with EMPeaks (including this fork), please cite the upstream papers.

- T. Matsumura, N. Nagamura, S. Akaho, K. Nagata, Y. Ando, *Sci. Technol. Adv. Mater.* **20**, 733 (2019). [doi:10.1080/14686996.2019.1620123](https://doi.org/10.1080/14686996.2019.1620123)
- T. Matsumura et al., *Sci. Technol. Adv. Mater.: Methods* **1**, 45 (2021). [doi:10.1080/27660400.2021.1899449](https://doi.org/10.1080/27660400.2021.1899449)
- If you use the background model: *Sci. Technol. Adv. Mater.: Methods* **3**, 2159753 (2023). [doi:10.1080/27660400.2022.2159753](https://doi.org/10.1080/27660400.2022.2159753)
- If you use deterministic annealing: *Sci. Technol. Adv. Mater.: Methods* **4**, 2373046 (2024). [doi:10.1080/27660400.2024.2373046](https://doi.org/10.1080/27660400.2024.2373046)
- If you use the TSDC model: *Sci. Technol. Adv. Mater.: Methods* **5**, 2441102 (2025). [doi:10.1080/27660400.2024.2441102](https://doi.org/10.1080/27660400.2024.2441102)

If you use the XRD extension, also cite this repository (URL and version) in addition to the above.

## Data handling

All figures and examples in this manual use synthetic data (`EMPeaks.XRD.synth`, `manual/scripts/`).

Before posting your own measurement data in Issues or as an example, get permission from the data owners (the sample provider and the person responsible for the project).
