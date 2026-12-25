# Review an infrastructure change

Reads a Terraform, OpenTofu, Bicep, CloudFormation or Ansible plan and says what is destroyed, what is exposed and what is unknown before applying it. Use it in infrastructure PRs, imports, module refactors or drift (IaC, terraform plan, state, moved).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Verdict by risk, questions and conditions for applying.

**Do not use it for:** Applying the change without approval.
