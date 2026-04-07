"use client";

import { useState } from "react";
import { api } from "@/api/api";
import { Input } from "@/components/ui/input";
import {
	Table,
	TableBody,
	TableCell,
	TableHead,
	TableHeader,
	TableRow,
} from "@/components/ui/table";

export default function GuidedLogsPage() {
	const [search, setSearch] = useState("");

	const { data: logs, isLoading } = api.exportLogs.useGetExportLogs({ search });

	const formatDate = (dateStr: string) => {
		return new Intl.DateTimeFormat("en-US", {
			year: "numeric",
			month: "short",
			day: "numeric",
			hour: "2-digit",
			minute: "2-digit",
			second: "2-digit",
		}).format(new Date(dateStr));
	};

	return (
		<div className="container mx-auto max-w-7xl px-4 py-8 sm:px-6">
			<div className="mb-6 flex flex-col gap-1">
				<h1 className="text-2xl font-semibold">Export Logs</h1>
				<p className="text-sm text-muted-foreground">
					A record of all data exports performed in the system.
				</p>
			</div>

			<div className="mb-4 max-w-sm">
				<Input
					placeholder="Search by name..."
					value={search}
					onChange={(e) => setSearch(e.target.value)}
				/>
			</div>

			<div className="rounded-md border">
				<Table>
					<TableHeader>
						<TableRow>
							<TableHead>Name</TableHead>
							<TableHead>Type</TableHead>
							<TableHead>Exported At</TableHead>
						</TableRow>
					</TableHeader>
					<TableBody>
						{isLoading && (
							<TableRow>
								<TableCell colSpan={3} className="py-8 text-center text-muted-foreground">
									Loading...
								</TableCell>
							</TableRow>
						)}
						{!isLoading && (!logs || logs.length === 0) && (
							<TableRow>
								<TableCell colSpan={3} className="py-8 text-center text-muted-foreground">
									{search ? "No logs match your search." : "No export logs yet."}
								</TableCell>
							</TableRow>
						)}
						{logs?.map((log) => (
							<TableRow key={log.id}>
								<TableCell className="font-medium">{log.name}</TableCell>
								<TableCell>
									<span
										className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
											log.data_type === "original"
												? "bg-blue-100 text-blue-800"
												: "bg-purple-100 text-purple-800"
										}`}
									>
										{log.data_type === "original" ? "Original" : "Enhanced"}
									</span>
								</TableCell>
								<TableCell className="text-muted-foreground">
									{formatDate(log.exported_at)}
								</TableCell>
							</TableRow>
						))}
					</TableBody>
				</Table>
			</div>
		</div>
	);
}
