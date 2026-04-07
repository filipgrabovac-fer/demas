import { useMutation } from "@tanstack/react-query";
import { apiClientFetch } from "@/api/apiClient";
import type { components } from "@/api/schema";

export const INTERNAL__usePostExportLog = () => {
	return useMutation({
		mutationFn: async (payload: components["schemas"]["ExportLogCreate"]) => {
			const response = await apiClientFetch.POST("/api/export-logs/", {
				body: payload,
			});
			return response.data;
		},
	});
};
