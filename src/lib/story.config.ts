export interface Contributor {
	name: string;
	link: string;
	role: string; // "Author" | "Illustrator" | "Collaborator" | "Researcher" | etc.
}

export interface StoryConfig {
	canonicalUrl: string;
	seoTitle: string;
	seoDescription: string;
	shareTitle: string;
	shareDescription: string;
	shareImgPath: string;
	shareImgAlt?: string;
	publishTime: string; // ISO 8601
	updateTime?: string;
	contributors: Contributor[];
	keywords?: string[];
}

export const story: StoryConfig = {
	canonicalUrl: 'https://diagramchasing.fun/YYYY/story-slug',
	seoTitle: 'Story Title — Diagram Chasing',
	seoDescription: 'One-sentence description for search engines.',
	shareTitle: 'Story Title',
	shareDescription: 'Pithy share card description.',
	shareImgPath: 'https://diagramchasing.fun/YYYY/story-slug/sharecard.jpg',
	publishTime: '2026-01-01T00:00:00.000Z',
	contributors: [{ name: 'Author Name', link: 'https://example.com', role: 'Author' }]
};
