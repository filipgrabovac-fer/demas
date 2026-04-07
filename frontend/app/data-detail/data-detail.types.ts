import type { components } from "@/api/schema";

export type NewColumn = {
	name: string;
	description: string;
	type?: components["schemas"]["FieldTypeEnum"];
};

export type SchemaField = {
	id?: number;
	name: string;
	description: string;
	type: components["schemas"]["FieldTypeEnum"];
	position: number;
	isOriginal: boolean;
};
