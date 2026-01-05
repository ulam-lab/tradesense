# C4 Model Documentation Guide

This directory follows the [C4 model](https://c4model.com/) for visualizing software architecture across four levels of abstraction:

1. **Context**: System scope and external interactions
2. **Container**: Major deployable components
3. **Component**: Internal structure of containers
4. **Code**: Detailed implementation (optional)

## Directory Structure

```
__docs__/C4/
├── 1_Context/       # High-level system context
├── 2_Container/     # Container architecture
├── 3_Component/     # Component-level details
├── 4_Code/          # Code structure (when needed)
├── diagrams/        # Mermaid/PlantUML source files
└── README.md        # This guide
```

## Documentation Standards

- Use Mermaid.js for all diagrams (`.mmd` files)
- Follow the [template prompts](#template-prompts) for each level
- Version all documents with timestamps
- Link to relevant code/files using GitHub permalinks

## Template Prompts

See individual directory READMEs for level-specific templates:

1. [Context Documentation Template](1_Context/README.md)
2. [Container Documentation Template](2_Container/README.md)
3. [Component Documentation Template](3_Component/README.md)
4. [Code Documentation Template](4_Code/README.md)

## Maintenance

```markdown
## Document Information
- **Last Updated**: $(date +%Y-%m-%d)
- **Owner**: [Team Name]
- **Review Cycle**: Quarterly
- **Next Review**: $(date -d "+3 months" +%Y-%m-%d)
```
