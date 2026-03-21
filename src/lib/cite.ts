export interface CslPerson {
	family?: string;
	given?: string;
}

export interface CslDate {
	'date-parts'?: number[][];
}

export interface CslEntry {
	id: string;
	type?: string;
	title?: string;
	author?: CslPerson[];
	editor?: CslPerson[];
	issued?: CslDate;
	accessed?: CslDate;
	'container-title'?: string;
	volume?: string | number;
	issue?: string | number;
	page?: string;
	publisher?: string;
	'publisher-place'?: string;
	URL?: string;
	DOI?: string;
	[key: string]: unknown;
}

export function formatAuthors(authors: CslPerson[] | undefined): string {
	if (!authors?.length) return '';
	if (authors.length === 1) return formatPerson(authors[0]);
	if (authors.length === 2) return `${formatPerson(authors[0])} & ${formatPerson(authors[1])}`;
	return `${formatPerson(authors[0])} et al.`;
}

function formatPerson(p: CslPerson): string {
	if (p.family && p.given) return `${p.family}, ${p.given.charAt(0)}.`;
	return p.family ?? p.given ?? '';
}

export function formatYear(date: CslDate | undefined): string {
	return date?.['date-parts']?.[0]?.[0]?.toString() ?? 'n.d.';
}
