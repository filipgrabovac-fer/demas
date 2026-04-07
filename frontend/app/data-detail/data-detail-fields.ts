import type { components } from "@/api/schema";
import type { InferredOriginalSchema } from "@/app/data-upload-form/data-upload-form";

import type { SchemaField } from "./data-detail.types";

export function apiDataFieldsToSchemaFields(
	rows: components["schemas"]["DataField"][],
): SchemaField[] {
	return [...rows]
		.sort((a, b) => (a.position ?? 0) - (b.position ?? 0))
		.map((r) => ({
			id: r.id,
			name: r.name,
			type: r.field_type,
			description: r.description ?? "",
			position: r.position ?? 0,
			isOriginal: true,
		}));
}

export function enhancedDataFieldsToSchemaFields(
	rows: components["schemas"]["EnhancedDataField"][],
): SchemaField[] {
	return [...rows]
		.sort((a, b) => (a.position ?? 0) - (b.position ?? 0))
		.map((r) => ({
			id: r.id,
			name: r.name,
			type: r.field_type,
			description: r.description ?? "",
			position: r.position ?? 0,
			isOriginal: false,
		}));
}

export function inferredSchemaToSchemaFields(
	inferred: InferredOriginalSchema,
): SchemaField[] {
	return Object.entries(inferred).map(([name, spec], index) => ({
		name,
		type: spec.type,
		description: spec.description ?? "",
		position: index,
		isOriginal: true,
	}));
}

export function schemaFieldsToDataFieldWrite(
	fields: SchemaField[],
): components["schemas"]["DataFieldWrite"][] {
	return fields
		.filter((f) => f.name.trim())
		.map((f, index) => ({
			...(f.id != null ? { id: f.id } : {}),
			name: f.name.trim(),
			field_type: f.type,
			description: f.description ?? "",
			position: index,
		}));
}
