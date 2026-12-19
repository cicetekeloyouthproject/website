# Login service for the website editor

The editor at https://cicetekelo.org/admin signs in with GitHub. GitHub needs a secret for that,
so this service keeps the secret on the Cicetekelo Google Cloud project and passes a token to the editor.

## Set up (once)

1. Deploy, from this folder, in the Cicetekelo Google Cloud project:
   `gcloud run deploy cicetekelo-login --source . --region europe-west1 --allow-unauthenticated --set-env-vars ALLOWED_ORIGIN=https://cicetekelo.org,GITHUB_CLIENT_ID=placeholder,GITHUB_CLIENT_SECRET=placeholder`
   and note the service URL (https://cicetekelo-login-....run.app).
2. Create a GitHub OAuth App in the organisation (Settings > Developer settings > OAuth Apps):
   Homepage URL `https://cicetekelo.org`, Authorization callback URL `<service URL>/callback`.
3. Put the app's Client ID and a new Client secret in the service (secret in Secret Manager), and redeploy.
4. In `admin/config.yml` set `base_url: <service URL>` and keep `auth_endpoint: auth`.

Each editor (Claudia, Lucky) needs a GitHub account with write access to the repository.
