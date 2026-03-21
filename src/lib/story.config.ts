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
	canonicalUrl: 'https://diagramchasing.fun/3019/the-housing-crisis-of-middle-earth',
	seoTitle: 'The Housing Crisis of Middle-earth — Diagram Chasing',
	seoDescription: 'Minas Tirith is overbuilt, the Shire is exclusionary, and nobody is talking about Osgiliath. An investigation.',
	shareTitle: 'The Housing Crisis of Middle-earth',
	shareDescription: 'Minas Tirith is overbuilt, the Shire is exclusionary, and nobody is talking about Osgiliath.',
	shareImgPath: 'https://diagramchasing.fun/3019/the-housing-crisis-of-middle-earth/sharecard.jpg',
	publishTime: '3019-03-25T00:00:00.000Z',
	contributors: [
		{ name: 'Samwise Gamgee', link: 'https://diagramchasing.fun', role: 'Reporting' },
		{ name: 'Faramir, Son of Denethor', link: 'https://diagramchasing.fun', role: 'Data' },
		{ name: 'Gandalf the White', link: 'https://diagramchasing.fun', role: 'Editor' }
	],
	keywords: ['middle-earth', 'urbanism', 'housing', 'minas tirith', 'shire']
};
