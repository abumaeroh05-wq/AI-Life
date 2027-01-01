# GitHub and Render setup

## GitHub

Repository: https://github.com/abumaeroh05-wq/AI-Life

The project source is stored in this repository. The default branch is main.

## Render Free deployment (manual)

1. Sign in to https://dashboard.render.com/.
2. Choose **New** → **Blueprint**.
3. Connect GitHub if Render asks for repository access.
4. Select `abumaeroh05-wq/AI-Life`.
5. Confirm Render detects the repository-root `render.yaml`.
6. Review the planned resources. It should create only one Web Service named `ai-life-alb001` using the **Free** plan in Singapore. It must not propose a paid instance, persistent disk, database, or changes to any existing service.
7. If the plan is not Free or shows any paid resource, stop and do not apply.
8. If the plan is correct, click **Apply** / **Create**.
9. Wait for the service to finish deploying. Open its generated `onrender.com` URL, then add `/health` to verify the API returns JSON with `"status":"ok"`.

## Free-tier limitations

Render Free services can sleep after inactivity. The filesystem is ephemeral, so SQLite and neural checkpoints can be lost on restart, redeploy or sleep. This setup is a demo, not guaranteed continuous autonomous operation or persistent memory. Do not add a paid disk or upgrade the instance unless you explicitly decide to pay.

## Local run

See README.md or README_TH.md for Python and Node.js setup.
