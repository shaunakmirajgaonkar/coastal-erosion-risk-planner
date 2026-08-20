# GitHub Setup

Repository: `coastal-erosion-risk-planner`

Description: `Privacy-conscious, local-first coastal erosion screening platform with explainable shoreline, storm, wave, satellite-change, sediment, and infrastructure exposure analytics.`

```bash
cd ~/Downloads/CoastalErosionRiskPlanner_Local
git init
git branch -M main
git add .
git commit -m "feat: add CoastGuard Local coastal erosion risk planner"
gh auth login
gh repo create coastal-erosion-risk-planner --public --description "Privacy-conscious, local-first coastal erosion screening platform with explainable shoreline, storm, wave, satellite-change, sediment, and infrastructure exposure analytics."
git remote add origin https://github.com/shaunakmirajgaonkar/coastal-erosion-risk-planner.git
git push -u origin main
```
