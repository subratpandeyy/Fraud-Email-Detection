"use client"

import { useState } from "react"
import { ThreatCard } from "./ThreatCard"
import { EmailAnalysis } from "./EmailAnalysis"
import { EmailAnalysisForm } from "./EmailAnalysisForm"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Shield, Activity, Settings, RefreshCw, AlertTriangle, CheckCircle } from "lucide-react"
import { useApiHealth } from "@/hooks/useApiHealth"
import type { EmailAnalysisResponse } from "@/services/api"

const mockEmails = [
  {
    id: "1",
    subject: "Urgent: Verify Your Account Now",
    sender: "security@suspicious-bank.com",
    timestamp: "2 minutes ago",
    threatScore: 92,
    status: "threat" as const,
    flags: ["Spoofed Domain", "Urgency Tactics", "Credential Harvesting"],
  },
  {
    id: "2",
    subject: "Weekly Newsletter - Security Updates",
    sender: "newsletter@cybersecurity.com",
    timestamp: "15 minutes ago",
    threatScore: 8,
    status: "safe" as const,
    flags: [],
  },
  {
    id: "3",
    subject: "Invoice #INV-2024-001",
    sender: "billing@company-typo.org",
    timestamp: "32 minutes ago",
    threatScore: 67,
    status: "suspicious" as const,
    flags: ["Domain Similarity", "Unexpected Attachment"],
  },
  {
    id: "4",
    subject: "Meeting reminder for tomorrow",
    sender: "colleague@company.com",
    timestamp: "1 hour ago",
    threatScore: 15,
    status: "scanning" as const,
    flags: [],
  },
]

export function SecurityDashboard() {
  const [recentAnalyses, setRecentAnalyses] = useState<EmailAnalysisResponse[]>([])
  const { health, modelStatus, isLoading, error, refetch } = useApiHealth()

  const handleAnalysisComplete = (result: EmailAnalysisResponse) => {
    setRecentAnalyses((prev) => [result, ...prev.slice(0, 9)]) // Keep last 10
  }

  const getSystemStatus = () => {
    if (isLoading) return { label: "Checking...", variant: "outline" as const, icon: RefreshCw }
    if (error) return { label: "Offline", variant: "destructive" as const, icon: AlertTriangle }
    if (health?.status === "healthy" && modelStatus?.model_loaded) {
      return { label: "System Active", variant: "outline" as const, icon: Activity }
    }
    return { label: "Degraded", variant: "secondary" as const, icon: AlertTriangle }
  }

  const systemStatus = getSystemStatus()

  return (
    <div className="min-h-screen bg-background p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-cyber-gradient shadow-glow-primary">
            <Shield className="h-6 w-6 text-white" />
          </div>
          <div>
            <h1 className="text-3xl font-bold bg-cyber-gradient bg-clip-text text-transparent">
              Email Fraud Detection
            </h1>
            <p className="text-muted-foreground">AI-powered email security monitoring</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <Badge variant={systemStatus.variant} className={systemStatus.variant === "outline" ? "text-success" : ""}>
            <systemStatus.icon
              className={`h-3 w-3 mr-1 ${systemStatus.label === "System Active" ? "animate-pulse-slow" : ""}`}
            />
            {systemStatus.label}
          </Badge>
          <Button variant="outline" size="sm" onClick={refetch} disabled={isLoading}>
            <RefreshCw className={`h-4 w-4 mr-2 ${isLoading ? "animate-spin" : ""}`} />
            Refresh
          </Button>
          <Button variant="outline" size="sm">
            <Settings className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* API Status Alert */}
      {error && (
        <Card className="border-destructive/20 bg-destructive/10">
          <CardContent className="pt-6">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="h-5 w-5 text-destructive" />
              <div>
                <p className="font-medium text-destructive">Backend API Unavailable</p>
                <p className="text-sm text-muted-foreground">
                  Unable to connect to the analysis backend. Using fallback mode.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Threat Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <ThreatCard
          title="Threats Blocked"
          count={recentAnalyses.filter((a) => a.status === "threat").length}
          icon="shield"
          variant="threat"
        />
        <ThreatCard title="Emails Analyzed" count={recentAnalyses.length} icon="check" variant="safe" />
        <ThreatCard
          title="Suspicious Flagged"
          count={recentAnalyses.filter((a) => a.status === "suspicious").length}
          icon="warning"
          variant="warning"
        />
        <ThreatCard title="Model Status" count={modelStatus?.model_loaded ? 1 : 0} icon="clock" variant="scanning" />
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Email Analysis Form and Results */}
        <div className="lg:col-span-2 space-y-4">
          <EmailAnalysisForm onAnalysisComplete={handleAnalysisComplete} />

          {recentAnalyses.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Activity className="h-5 w-5 mr-2 text-accent" />
                  Recent Email Analysis
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {recentAnalyses.map((analysis) => (
                  <EmailAnalysis
                    key={analysis.id}
                    email={{
                      id: analysis.id,
                      subject: analysis.subject,
                      sender: analysis.sender,
                      timestamp: analysis.timestamp,
                      threatScore: analysis.threat_score,
                      status: analysis.status,
                      flags: analysis.flags,
                    }}
                  />
                ))}
              </CardContent>
            </Card>
          )}
        </div>

        {/* Security Metrics */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Model Performance</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-center space-y-2">
                <div className="text-4xl font-bold text-success">
                  {modelStatus?.accuracy ? `${(modelStatus.accuracy * 100).toFixed(1)}%` : "N/A"}
                </div>
                <p className="text-sm text-muted-foreground">Model Accuracy</p>
                <Badge
                  variant="outline"
                  className={modelStatus?.model_loaded ? "text-success" : "text-muted-foreground"}
                >
                  {modelStatus?.model_loaded ? (
                    <>
                      <CheckCircle className="h-3 w-3 mr-1" />
                      Model Loaded
                    </>
                  ) : (
                    <>
                      <AlertTriangle className="h-3 w-3 mr-1" />
                      Model Not Loaded
                    </>
                  )}
                </Badge>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Analysis Statistics</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm">Total Analyzed</span>
                <Badge variant="outline">{recentAnalyses.length}</Badge>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm">High Risk</span>
                <Badge variant="destructive">{recentAnalyses.filter((a) => a.threat_score >= 80).length}</Badge>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm">Average Threat Score</span>
                <Badge variant="outline">
                  {recentAnalyses.length > 0
                    ? Math.round(recentAnalyses.reduce((sum, a) => sum + a.threat_score, 0) / recentAnalyses.length)
                    : 0}
                  %
                </Badge>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>System Status</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm">API Status</span>
                <Badge variant="outline" className={health?.status === "healthy" ? "text-success" : "text-destructive"}>
                  {health?.status || "Unknown"}
                </Badge>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm">Model Version</span>
                <Badge variant="outline">{modelStatus?.model_version || "N/A"}</Badge>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm">Last Updated</span>
                <Badge variant="outline" className="text-xs">
                  {modelStatus?.last_trained ? new Date(modelStatus.last_trained).toLocaleDateString() : "Never"}
                </Badge>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
