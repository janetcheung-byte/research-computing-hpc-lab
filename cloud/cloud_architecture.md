# Cloud Extension: Conceptual Research Workflow

This is a conceptual architecture, not a deployed system or a recommendation to move restricted research data to a public cloud.

```mermaid
flowchart LR
    A[Researcher] --> B[Approved identity and access]
    B --> C[Approved data storage]
    C --> D[Compute environment]
    D --> E[Python analysis]
    E --> F[Results and logs]
    F --> G[Researcher review]
```

## On-premises HPC and cloud: questions to compare

| Consideration | On-premises HPC | Cloud compute |
|---|---|---|
| Capacity | Shared institutional cluster | Provisioned cloud resources |
| Access | Campus identity and cluster policy | Cloud identity and account policy |
| Cost model | Institutional allocation and operating cost | Metered resource and storage charges |
| Scaling | Subject to cluster capacity and scheduler | Can scale within quotas and budget |
| Data governance | Institutional storage and controls | Must validate cloud service, region, controls, and agreements |

## Questions before any cloud use

- Is the data approved for the proposed cloud environment?
- Which institution-approved cloud account and services may be used?
- What identity, encryption, network, and audit controls are required?
- Who pays for compute, storage, and data transfer?
- How will resources be shut down and data retained or deleted?

For an interview, emphasize that cloud suitability depends on institutional governance, research needs, security, and cost—not simply technical availability.
