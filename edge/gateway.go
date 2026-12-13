package main

import (
"encoding/json"
"fmt"
"log"
"math/rand"
"net/http"
"sync"
"time"
)

type TelemetrySignal struct {
Timestamp       string  `json:"timestamp_utc"`
NodeID          string  `json:"node_id"`
InflationShock  float64 `json:"recommended_inflation_shock_pct"`
VendorRiskDrift float64 `json:"recommended_vendor_risk_drift"`
BudgetHaircut   int     `json:"recommended_budget_haircut_pct"`
AlertLevel      string  `json:"alert_level"`
}

type GatewayState struct {
mu      sync.RWMutex
current TelemetrySignal
}

func (g *GatewayState) refreshLoop() {
ticker := time.NewTicker(3 * time.Second)
defer ticker.Stop()
for range ticker.C {
shock := 1.5 + rand.Float64()*6.5
drift := 0.010 + rand.Float64()*0.045
haircut := 8 + rand.Intn(22)
level := "NORMAL"
if shock > 6.0 || drift > 0.042 {
level = "ELEVATED_STRESS"
}
g.mu.Lock()
g.current = TelemetrySignal{
Timestamp:       time.Now().UTC().Format(time.RFC3339),
NodeID:          "EDGE-JKT-NORTH-01",
InflationShock:  float64(int(shock*10)) / 10.0,
VendorRiskDrift: float64(int(drift*1000)) / 1000.0,
BudgetHaircut:   haircut,
AlertLevel:      level,
}
g.mu.Unlock()
}
}

func main() {
state := &GatewayState{
current: TelemetrySignal{
Timestamp:       time.Now().UTC().Format(time.RFC3339),
NodeID:          "EDGE-JKT-NORTH-01",
InflationShock:  3.0,
VendorRiskDrift: 0.025,
BudgetHaircut:   12,
AlertLevel:      "NORMAL",
},
}
go state.refreshLoop()

http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
w.Header().Set("Content-Type", "application/json")
w.Header().Set("Access-Control-Allow-Origin", "*")
fmt.Fprint(w, `{"status":"OK","service":"erp-edge-telemetry-go","version":"1.7.0"}`)
})

http.HandleFunc("/telemetry/stream", func(w http.ResponseWriter, r *http.Request) {
w.Header().Set("Content-Type", "application/json")
w.Header().Set("Access-Control-Allow-Origin", "*")
state.mu.RLock()
defer state.mu.RUnlock()
_ = json.NewEncoder(w).Encode(state.current)
})

addr := ":8090"
log.Printf("[GO-EDGE] ERP Telemetry Gateway listening on %s", addr)
log.Fatal(http.ListenAndServe(addr, nil))
}
