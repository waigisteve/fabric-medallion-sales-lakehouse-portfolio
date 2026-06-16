# GitHub Push Commands

Use these commands from the project folder after creating a new empty GitHub repository.

```bash
cd fabric-medallion-sales-lakehouse-portfolio

git init
git branch -M main
git add .
git commit -m "Add Microsoft Fabric medallion lakehouse portfolio project"

git remote add origin https://github.com/<your-username>/fabric-medallion-sales-lakehouse-portfolio.git
git push -u origin main
```

If the remote already exists:

```bash
git remote set-url origin https://github.com/<your-username>/fabric-medallion-sales-lakehouse-portfolio.git
git push -u origin main
```
