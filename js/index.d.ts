/** Related words and phrases for a word, strongest first. Empty if the word is not in the list. */
export function related(word: string, n?: number): string[]
/** The same as `related`. */
export function search(word: string, n?: number): string[]
/** The words whose lists contain this word. */
export function reverseSearch(word: string): string[]
/** Familiarity rank among all English terms; 1 is the most familiar. Null if the word is not in the list. */
export function familiarity(word: string): number | null
export function has(word: string): boolean
/** Every headword, in alphabetical order. */
export function words(): string[]
