
export async function handle({ event, resolve }) {
  const analyticsId = process.env.ANALYTICS_ID || '';
  const baseUrl = process.env.BASE_URL || '';

  if (import.meta.env.PROD && analyticsId) {
    event.locals.analyticsID = analyticsId;
    event.locals.baseUrl = baseUrl;
  }

  return resolve(event, {
    transformPageChunk: ({ html }) => {
      return html
        .replace('%baseURL%', event.locals.baseUrl || '')
        .replace('%analyticsID%', event.locals.analyticsID || '');
    }
  });
}
