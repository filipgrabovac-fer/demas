import { INTERNAL__dataUploadFormApi } from "@/app/data-upload-form/_data-upload-form.api";
import { INTERNAL__dataOverviewApi } from "@/app/data-overview/_data-overview.api";
import { exportLogsApi } from "@/app/export-logs/_export-logs.api";

export const api = {
	dataUploadForm: INTERNAL__dataUploadFormApi,
	dataOverview: INTERNAL__dataOverviewApi,
	exportLogs: exportLogsApi,
};
