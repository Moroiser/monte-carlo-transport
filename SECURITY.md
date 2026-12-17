# Security, Licensing & Scientific Integrity Policy

## Scope of This Repository

`monte-carlo-transport` is a **read-only documentation, navigation, and static verification skill**. It does not execute external Monte Carlo binaries automatically, does not transmit user files over the network, and does not bundle restricted physics software or nuclear data.

## Strictly Prohibited Contributions

Never submit pull requests, issues, or examples containing:
1. Export-controlled or registration-restricted binaries, installers, manuals, or nuclear data libraries (`MCNP`, `PHITS`, `FLUKA`, `Serpent`, `SCALE`, `PENELOPE`, `RMC`, `SuperMC`, etc.).
2. Proprietary facility CAD models, clinical patient data, unpublished confidential shielding decks, hostnames, internal IP addresses, or credentials.
3. Unverified claims of physical validation or silently bypassed statistical/geometry errors.

## Reporting Security or Scientific Advisory Issues

- If you discover a de-identification leak, unsafe script behavior, or a **critical version-specific transport physics bug** (such as the PHITS 3.36–3.37 GEM evaporation isotropy bug fixed in 3.371), please report it with a reproducible public citation (official release note, DOI, or upstream commit).
