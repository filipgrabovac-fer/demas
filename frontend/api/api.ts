import { INTERNAL__dataUploadFormApi } from "@/app/data-upload-form/_data-upload-form.api";
import { INTERNAL__dataOverviewApi } from "@/app/data-overview/_data-overview.api";
import { INTERNAL__vibecodedLogsApi } from "@/app/vibecoded-logs/_vibecoded-logs.api";

export const api = {
	dataUploadForm: INTERNAL__dataUploadFormApi,
	dataOverview: INTERNAL__dataOverviewApi,
	vibecodedLogs: INTERNAL__vibecodedLogsApi,
};
