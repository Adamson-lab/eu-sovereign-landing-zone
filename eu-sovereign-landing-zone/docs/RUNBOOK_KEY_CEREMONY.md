# Runbook: Managed HSM security-domain ceremony
1. Set `enable_managed_hsm=true`, apply. HSM is provisioned but **inactive**.
2. Convene ≥3 custodians (quorum e.g. 2-of-3) with hardware-encrypted USB media, witnessed, no recording devices.
3. Generate ≥3 RSA 2048 public keys offline; run `az keyvault security-domain download --hsm-name <name> --sd-wrappingkeys k1.cer k2.cer k3.cer --sd-quorum 2 --security-domain-file sd.json`.
4. Split wrapped file shares to separate safes (different sites). Record in ceremony log; sign.
5. Quarterly: dry-run restore into a throwaway HSM in the secondary EU region. If you cannot restore, you do not have a key.
