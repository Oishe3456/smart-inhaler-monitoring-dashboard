const configured = process.env.NEXT_PUBLIC_API_BASE_URL;

if (!configured) {
  throw new Error(
    "NEXT_PUBLIC_API_BASE_URL is not set. Copy apps/web/.env.example to apps/web/.env.",
  );
}

/** Address of the API as seen by the browser, without a trailing slash. */
export const API_BASE_URL = configured.replace(/\/+$/, "");
