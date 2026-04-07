import { mergeQueryKeys } from "@lukemorales/query-key-factory";
import { INTERNAL__dataOverviewQueries } from "@/app/data-overview/_data-overview.queries";
import { INTERNAL__vibecodedLogsQueries } from "@/app/vibecoded-logs/_vibecoded-logs.queries";

export const queries = mergeQueryKeys(
	INTERNAL__dataOverviewQueries,
	INTERNAL__vibecodedLogsQueries,
);
