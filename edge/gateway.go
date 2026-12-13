package main

import (
"encoding/json"
"fmt"
"log"
"math"
"math/rand"
"net/http"
"os"
"sync"
"time"
)

type SensorNode struct {
NodeID          string  `json:"node_id"`
Region          string  `json:"region"`
LatencyMs       int     `json:"latency_ms"`
InflationShock  float64 `json:"recommended_inflation_shock_pct"`
VendorRiskDrift float64 `json:"recommended_vendor_risk_drift"`
BudgetHaircut   int     `json:"recommended_budget_haircut_pct"`
AlertLevel      string  `json:"alert_level"`
TimestampUTC    string  `json:"timestamp_utc"`
}

type AggregatedTelemetry struct {
TimestampUTC          string       `json:"timestamp_utc"`
NodeID                string       `json:"node_id"`
ActiveNodes           int          `json:"active_nodes"`
InflationShock        float64      `json:"recommended_inflation_shock_pct"`
VendorRiskDrift       float64      `json:"recommended_vendor_risk_drift"`
BudgetHaircut         int          `json:"recommended_budget_haircut_pct"`
AlertLevel            string       `json:"alert_level"`
Nodes                 []SensorNode `json:"nodes"`
RecentHistoryCount    int          `json:"recent_history_count"`
}

type GatewayHub struct {
mu      sync.RWMutex
latest  AggregatedTelemetry
history []AggregatedTelemetry
}

func roundTo(val float64, decimals int) float64 {
pow := math.Pow(10, float64(decimals))
return math.Round(val*pow) / pow
}

func sampleCluster() AggregatedTelemetry {
regions := []struct {
id     string
region string
}{
{"EDGE-JKT-NORTH-01", "Jakarta Utara Industrial Hub"},
{"EDGE-CIK-EAST-02", "Cikarang Automation Corridor"},
{"EDGE-SBY-PORT-03", "Surabaya Maritime Logistics"},
}

nodes := make([]SensorNode, 0, len(regions))
var sumShock, sumDrift float64
var sumHaircut int
now := time.Now().UTC().Format(time.RFC3339)

for _, r := range regions {
shock := roundTo(1.5+rand.Float64()*6.5, 1)
drift := roundTo(0.010+rand.Float64()*0.045, 3)
haircut := 8 + rand.Intn(22)
level := "NORMAL"
if shock > 6.0 || drift > 0.042 {
level = "ELEVATED_STRESS"
}
sumShock += shock
sumDrift += drift
sumHaircut += haircut
nodes = append(nodes, SensorNode{
NodeID:          r.id,
Region:          r.region,
LatencyMs:       12 + rand.Intn(35),
InflationShock:  shock,
VendorRiskDrift: drift,
BudgetHaircut:   haircut,
AlertLevel:      level,
TimestampUTC:    now,
})
}

n := float64(len(nodes))
avgShock := roundTo(sumShock/n, 1)
avgDrift := roundTo(sumDrift/n, 3)
avgHaircut := int(math.Round(float64(sumHaircut) / n))
clusterAlert := "NORMAL"
if avgShock > 5.2 || avgDrift > 0.038 {
clusterAlert = "CLUSTER_HIGH_STRESS"
}

return AggregatedTelemetry{
TimestampUTC:    now,
NodeID:          "CLUSTER-ID-WEST-01",
ActiveNodes:     len(nodes),
InflationShock:  avgShock,
VendorRiskDrift: avgDrift,
BudgetHaircut:   avgHaircut,
AlertLevel:      clusterAlert,
Nodes:           nodes,
}
}

func (h *GatewayHub) startCollector(interval time.Duration) {
ticker := time.NewTicker(interval)
defer ticker.Stop()
for range ticker.C {
snap := sampleCluster()
h.mu.Lock()
h.history = append(h.history, snap)
if len(h.history) > 50 {
h.history = h.history[len(h.history)-50:]
}
snap.RecentHistoryCount = len(h.history)
h.latest = snap
h.mu.Unlock()
}
}

func enableCORS(w http.ResponseWriter) {
w.Header().Set("Content-Type", "application/json")
w.Header().Set("Access-Control-Allow-Origin", "*")
w.Header().Set("Access-Control-Allow-Methods", "GET, OPTIONS")
}

func main() {
initial := sampleCluster()
initial.RecentHistoryCount = 1
hub := &GatewayHub{
latest:  initial,
history: []AggregatedTelemetry{initial},
}
go hub.startCollector(3 * time.Second)

http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
enableCORS(w)
fmt.Fprint(w, `{"status":"OK","service":"erp-edge-telemetry-go","version":"3.0.0"}`)
})

http.HandleFunc("/metrics", func(w http.ResponseWriter, r *http.Request) {
hub.mu.RLock()
snap := hub.latest
hub.mu.RUnlock()
w.Header().Set("Content-Type", "text/plain; version=0.0.4")
fmt.Fprintf(w, "# HELP erp_edge_inflation_shock_pct Current cluster inflation shock\n")
fmt.Fprintf(w, "# TYPE erp_edge_inflation_shock_pct gauge\nerp_edge_inflation_shock_pct %.2f\n", snap.InflationShock)
fmt.Fprintf(w, "# HELP erp_edge_vendor_risk_drift Current vendor drift index\n")
fmt.Fprintf(w, "# TYPE erp_edge_vendor_risk_drift gauge\nerp_edge_vendor_risk_drift %.4f\n", snap.VendorRiskDrift)
fmt.Fprintf(w, "# HELP erp_edge_active_nodes Active industrial edge nodes\n")
fmt.Fprintf(w, "# TYPE erp_edge_active_nodes gauge\nerp_edge_active_nodes %d\n", snap.ActiveNodes)
})

http.HandleFunc("/telemetry/stream", func(w http.ResponseWriter, r *http.Request) {
enableCORS(w)
hub.mu.RLock()
defer hub.mu.RUnlock()
_ = json.NewEncoder(w).Encode(hub.latest)
})

http.HandleFunc("/telemetry/history", func(w http.ResponseWriter, r *http.Request) {
enableCORS(w)
hub.mu.RLock()
defer hub.mu.RUnlock()
_ = json.NewEncoder(w).Encode(hub.history)
})

port := os.Getenv("EDGE_PORT")
if port == "" {
port = "8090"
}
log.Printf("[GO-EDGE] Multi-Node Industrial Telemetry Gateway listening on :%s", port)
log.Fatal(http.ListenAndServe(":"+port, nil))
}
