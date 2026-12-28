# Brazilian motor insurance | Power BI

The five pages cover portfolio totals, claims, geographic risk, vehicle risk and data quality. The model uses Direct Lake on OneLake. This source template contains report and model definitions only. The Lakehouse data and credentials are excluded.

## Connect in Fabric

1. Prepare the six Gold tables matching the names and columns in the model's definition/tables folder.
2. In definition/expressions.tmdl replace WORKSPACE_ID and LAKEHOUSE_ID with your Fabric workspace and Lakehouse IDs in a deployment copy. Keep the public template unchanged.
3. Connect the folder containing both item folders through Fabric Git integration. The report references its sibling model by relative path. The items have new logical IDs. Use a test workspace first, configure OneLake permissions and refresh the model.
4. Run check-totals.dax in DAX query view. Ratio measures return fractions. The original snapshot had 1,478,296 claims, 7,329,003,417.35 premium and a 62.42% loss ratio.

## Interpretation

Unknown vehicle premium counts missing vehicle groups. It represents 4.92% of portfolio premium. The known-age chart excludes unknown ages locally. Portfolio totals include those records. The original vehicle dimension remains hidden for compatibility. Use the enriched table for analysis.

## Relationships

Filters flow from the dimension to the fact table.

| Dimension (one) | Fact (many) |
|---|---|
| dim_vehicle.vehicle_key | fact_insurance.vehicle_key |
| dim_vehicle.vehicle_key | fact_claims.vehicle_key |
| dim_geography_enriched.geography_key | fact_insurance.geography_key |
| dim_geography_enriched.geography_key | fact_claims.geography_key |
| dim_claim_type.claim_type_key | fact_claims.claim_type_key |
| dim_vehicle_enriched.vehicle_key | fact_insurance.vehicle_key |
| dim_vehicle_enriched.vehicle_key | fact_claims.vehicle_key |

## Measures

### Total Claims

```dax
Total Claims =
SUM ( fact_claims[claim_count] )
```

### Total Claim Amount

```dax
Total Claim Amount =
SUM ( fact_claims[claim_amount] )
```

### Claim Severity

```dax
Claim Severity =
DIVIDE (
    [Total Claim Amount],
    [Total Claims]
)
```

### Total Premium

```dax
Total Premium =
SUM ( fact_insurance[total_premium] )
```

### Total Exposure

```dax
Total Exposure =
SUM ( fact_insurance[total_exposure] )
```

### Loss Ratio

```dax
Loss Ratio =
DIVIDE (
    [Total Claim Amount],
    [Total Premium]
)
```

### Claim Frequency

```dax
Claim Frequency =
DIVIDE (
    [Total Claims],
    [Total Exposure]
)
```

### Pure Premium

```dax
Pure Premium =
DIVIDE (
    [Total Claim Amount],
    [Total Exposure]
)
```

### Unknown Vehicle Premium

```dax
Unknown Vehicle Premium =
CALCULATE(
    [Total Premium],
    dim_vehicle_enriched[missing_vehicle_group] = TRUE()
)
```

### Unknown Vehicle Premium %

```dax
Unknown Vehicle Premium % =
DIVIDE(
    [Unknown Vehicle Premium],
    [Total Premium]
)
```

