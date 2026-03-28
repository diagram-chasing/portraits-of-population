
export async function handle({ event, resolve }) {
  const analyticsId = "portraits-of-population";
  const baseUrl = "https://portraits-of-population.netlify.app/";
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