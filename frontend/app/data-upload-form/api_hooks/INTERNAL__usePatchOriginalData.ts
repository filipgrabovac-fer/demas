import { apiClientFetch } from "@/api/apiClient";
import type { components } from "@/api/schema";
import { useMutation } from "@tanstack/react-query";

export const INTERNAL__usePatchOriginalData = () => {
	return useMutation({
		mutationFn: async ({
			id,
			body,
		}: {
			id: number;
			body: components["schemas"]["PatchedOriginalDataUpdate"];
		}) => {
			const response = await apiClientFetch.PATCH("/api/original-data/{id}/", {
				params: { path: { id } },
				body,
			});
			const { error } = response;
			if (error) {
				throw new Error("Failed to update original data", { cause: error });
			}
			return response.data;
		},
	});
};
