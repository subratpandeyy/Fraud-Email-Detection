"use client"

import { useState, useCallback } from "react"
import { apiService, type EmailAnalysisRequest, type EmailAnalysisResponse } from "@/services/api"
import { useToast } from "@/hooks/use-toast"

export interface UseEmailAnalysisReturn {
  analyzeEmail: (email: EmailAnalysisRequest) => Promise<EmailAnalysisResponse | null>
  isAnalyzing: boolean
  error: string | null
  lastResult: EmailAnalysisResponse | null
}

export function useEmailAnalysis(): UseEmailAnalysisReturn {
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [lastResult, setLastResult] = useState<EmailAnalysisResponse | null>(null)
  const { toast } = useToast()

  const analyzeEmail = useCallback(
    async (email: EmailAnalysisRequest): Promise<EmailAnalysisResponse | null> => {
      setIsAnalyzing(true)
      setError(null)

      try {
        const result = await apiService.analyzeEmail(email)
        setLastResult(result)

        // Show toast based on threat level
        if (result.threat_score >= 80) {
          toast({
            title: "Threat Detected",
            description: `High-risk email detected with ${result.threat_score}% threat score`,
            variant: "destructive",
          })
        } else if (result.threat_score >= 50) {
          toast({
            title: "Suspicious Email",
            description: `Email flagged as suspicious with ${result.threat_score}% threat score`,
            variant: "default",
          })
        }

        return result
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : "Analysis failed"
        setError(errorMessage)

        toast({
          title: "Analysis Failed",
          description: errorMessage,
          variant: "destructive",
        })

        return null
      } finally {
        setIsAnalyzing(false)
      }
    },
    [toast],
  )

  return {
    analyzeEmail,
    isAnalyzing,
    error,
    lastResult,
  }
}
