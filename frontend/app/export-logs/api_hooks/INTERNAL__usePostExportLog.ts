import { useMutation } from "@tanstack/react-query";
import { apiClientFetch } from "@/api/apiClient";
import type { components } from "@/api/schema";

export const INTERNAL__usePostExportLog = () => {
	return useMutation({
		mutationFn: async (payload: components["schemas"]["ExportLogRequest"]) => {
			const response = await apiClientFetch.POST("/api/export-logs/", {
				body: payload,
			});

			const { error } = response;
			if (error) {
				throw new Error("Failed to create export log", { cause: error });
			}

			return response.data;
		},
	});
};
