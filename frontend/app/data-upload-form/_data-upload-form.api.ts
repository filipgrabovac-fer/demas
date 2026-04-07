import { INTERNAL__usePatchOriginalData } from "./api_hooks/INTERNAL__usePatchOriginalData";
import { INTERNAL__usePostOriginalData } from "./api_hooks/INTERNAL__usePostOriginalData";
import { INTERNAL__usePostEnhanceData } from "./api_hooks/usePostEnhanceData";

export const INTERNAL__dataUploadFormApi = {
	usePostEnhanceData: INTERNAL__usePostEnhanceData,
	usePostOriginalData: INTERNAL__usePostOriginalData,
	usePatchOriginalData: INTERNAL__usePatchOriginalData,
};
