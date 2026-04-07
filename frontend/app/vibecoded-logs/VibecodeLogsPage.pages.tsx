"use client";

import { useState } from "react";
import { api } from "@/api/api";
import { Input } from "@/components/ui/input";

export const VibecodeLogsPage = () => {
	const [search, setSearch] = useState("");

	const { data: logs, isLoading, error } = api.vibecodedLogs.useGetExportLogs({ search: search || undefined });

	return (
		<div className="container mx-auto max-w-7xl px-4 py-6 sm:px-6 sm:py-8 lg:px-8">
			<div className="mb-6 sm:mb-8">
				<h1 className="text-2xl font-bold sm:text-3xl">Export Logs</h1>
				<p className="mt-2 text-sm text-muted-foreground sm:text-base">
					A record of all data exports performed in the system
				</p>
			</div>

			<div className="mb-6">
				<Input
					type="text"
					placeholder="Search by name..."
					value={search}
					onChange={(e) => setSearch(e.target.value)}
					className="max-w-sm"
				/>
			</div>

			{isLoading && (
				<div className="text-center text-muted-foreground">Loading...</div>
			)}

			{error && (
				<div className="rounded-md border border-destructive bg-destructive/10 p-4 text-destructive">
					Error loading logs: {error.message}
				</div>
			)}

			{!isLoading && !error && (!logs || logs.length === 0) && (
				<div className="rounded-md border border-border p-8 text-center text-muted-foreground">
					{search ? `No logs found matching "${search}".` : "No export logs yet."}
				</div>
			)}

			{logs && logs.length > 0 && (
				<div className="rounded-md border border-border overflow-hidden">
					<table className="w-full text-sm">
						<thead className="bg-muted/50">
							<tr>
								<th className="px-4 py-3 text-left font-medium text-muted-foreground">
									Type
								</th>
								<th className="px-4 py-3 text-left font-medium text-muted-foreground">
									Name
								</th>
								<th className="px-4 py-3 text-left font-medium text-muted-foreground">
									Exported At
								</th>
							</tr>
						</thead>
						<tbody className="divide-y divide-border">
							{logs.map((log) => (
								<tr key={log.id} className="hover:bg-muted/30 transition-colors">
									<td className="px-4 py-3">
										<span
											className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
												log.data_type === "original"
													? "bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-300"
													: "bg-green-100 text-green-700 dark:bg-green-900 dark:text-green-300"
											}`}
										>
											{log.data_type === "original" ? "Original" : "Enhanced"}
										</span>
									</td>
									<td className="px-4 py-3 font-medium">{log.data_name}</td>
									<td className="px-4 py-3 text-muted-foreground">
										{new Date(log.exported_at).toLocaleString()}
									</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			)}
		</div>
	);
};
