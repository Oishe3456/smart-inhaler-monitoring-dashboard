import { DataModeBadge } from "@/components/status/DataModeBadge";
import type { ModuleProvenance } from "@/lib/api/types";
import { SOURCE_TYPE_LABELS, VALIDATION_LABELS } from "@/lib/constants/labels";

import { Card } from "./Card";
import { Fact, Facts } from "./Facts";
import { Timestamp } from "./Timestamp";

const UNAVAILABLE = "Unavailable";

/** Where the values of one module come from (BR-05). */
export function ProvenanceCard({ provenance }: { provenance: ModuleProvenance }) {
  const { data_mode, source, validation_status, record_count, last_measured_at } = provenance;
  return (
    <Card title="Data source" aside={<DataModeBadge mode={data_mode} />}>
      <Facts className="grid-cols-2 md:grid-cols-3">
        <Fact name="Source">
          {source ? <span translate="no">{source.source_id}</span> : UNAVAILABLE}
        </Fact>
        <Fact name="Type">{source ? SOURCE_TYPE_LABELS[source.source_type] : UNAVAILABLE}</Fact>
        <Fact name="Version">{source?.version ?? UNAVAILABLE}</Fact>
        <Fact name="Validation">
          {validation_status ? VALIDATION_LABELS[validation_status] : UNAVAILABLE}
        </Fact>
        <Fact name="Records">{record_count}</Fact>
        <Fact name="Last measured">
          {last_measured_at ? <Timestamp value={last_measured_at} /> : UNAVAILABLE}
        </Fact>
      </Facts>
    </Card>
  );
}
