import { createQueryKeys } from "@lukemorales/query-key-factory";
import { apiClientFetch } from "@/api/apiClient";

export const INTERNAL__vibecodedLogsQueries = createQueryKeys("vibecodedLogs", {
	getExportLogs: ({ search }: { search?: string } = {}) => ({
		queryKey: ["getExportLogs", search ?? ""],
		queryFn: async () => {
			const response = await apiClientFetch.GET("/api/export-logs/", {
				params: {
					query: search ? { search } : undefined,
				},
			});

			const { error } = response;
			if (error) {
				throw new Error("Failed to fetch export logs", { cause: error });
			}

			return response.data;
		},
	}),
});
