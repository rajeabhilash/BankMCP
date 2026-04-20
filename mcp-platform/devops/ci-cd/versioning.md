# Versioning And Rollback

- Semantic versioning for framework and server images
- Immutable image tags: git SHA plus semantic tag on release
- Blue/green or revision-based rollout through Azure Container Apps
- Rollback path: shift traffic to prior healthy revision, keep previous APIM revision available until validation completes
- Environment progression: `dev` -> `stage` -> `prod`
