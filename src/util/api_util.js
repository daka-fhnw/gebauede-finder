export function sendApiQuery(
  baseUrl,
  proxyUrl,
  apiKey,
  model,
  prompt,
  imgDataUrl,
  temperature,
  maxTokens,
) {
  const headers = { "Content-Type": "application/json" };
  if (apiKey.trim()) {
    headers.Authorization = `Bearer ${apiKey.trim()}`;
  }
  const apiUrl = `${baseUrl.trim().replace(/\/+$/, "")}/chat/completions`;
  const requestUrl = (proxyUrl ? proxyUrl : apiUrl);
  if (proxyUrl) {
    headers["X-Target-URL"] = apiUrl;
  }
  return fetch(requestUrl, {
    method: "POST",
    headers,
    body: JSON.stringify({
      model: model.trim(),
      messages: [
        {
          role: "user",
          content: [
            { type: "text", text: prompt },
            { type: "image_url", image_url: { url: imgDataUrl } },
          ],
        },
      ],
      temperature: temperature,
      max_tokens: maxTokens,
      stream: false,
    }),
  });
}
