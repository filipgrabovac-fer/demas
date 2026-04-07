import { useQuery } from "@tanstack/react-query";
import { queries } from "@/api/queries";

export const INTERNAL__useGetExportLogs = ({ search }: { search?: string } = {}) => {
	return useQuery({
		...queries.vibecodedLogs.getExportLogs({ search }),
	});
};
