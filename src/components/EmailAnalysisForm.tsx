"use client"

import type React from "react"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Label } from "@/components/ui/label"
import { Loader2, Mail, Send } from "lucide-react"
import { useEmailAnalysis } from "@/hooks/useEmailAnalysis"
import type { EmailAnalysisRequest } from "@/services/api"

interface EmailAnalysisFormProps {
  onAnalysisComplete?: (result: any) => void
}

export function EmailAnalysisForm({ onAnalysisComplete }: EmailAnalysisFormProps) {
  const [formData, setFormData] = useState<EmailAnalysisRequest>({
    subject: "",
    sender: "",
    content: "",
  })

  const { analyzeEmail, isAnalyzing, error } = useEmailAnalysis()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!formData.subject || !formData.sender || !formData.content) {
      return
    }

    const result = await analyzeEmail(formData)
    if (result && onAnalysisComplete) {
      onAnalysisComplete(result)
    }
  }

  const handleInputChange = (field: keyof EmailAnalysisRequest, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }))
  }

  const loadSampleEmail = (type: "safe" | "suspicious" | "threat") => {
    const samples = {
      safe: {
        subject: "Weekly Newsletter - Security Updates",
        sender: "newsletter@cybersecurity.com",
        content:
          "Here are this week's cybersecurity updates and best practices for staying safe online. Our team has compiled the latest threat intelligence and security recommendations.",
      },
      suspicious: {
        subject: "Account Verification Required",
        sender: "security@bank-similar.net",
        content:
          "We need to verify your account details due to suspicious activity. Please confirm your login credentials to maintain account access.",
      },
      threat: {
        subject: "URGENT: Verify Your Account Now!",
        sender: "security@suspicious-bank.com",
        content:
          "Your account has been suspended due to suspicious activity. Click here to verify immediately or lose access forever! Act now to avoid permanent closure.",
      },
    }

    setFormData(samples[type])
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Mail className="h-5 w-5 mr-2" />
          Email Analysis
        </CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="sender">Sender Email</Label>
            <Input
              id="sender"
              type="email"
              placeholder="sender@example.com"
              value={formData.sender}
              onChange={(e) => handleInputChange("sender", e.target.value)}
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="subject">Subject Line</Label>
            <Input
              id="subject"
              placeholder="Email subject"
              value={formData.subject}
              onChange={(e) => handleInputChange("subject", e.target.value)}
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="content">Email Content</Label>
            <Textarea
              id="content"
              placeholder="Email body content..."
              value={formData.content}
              onChange={(e) => handleInputChange("content", e.target.value)}
              rows={6}
              required
            />
          </div>

          {error && <div className="text-sm text-destructive bg-destructive/10 p-3 rounded-md">{error}</div>}

          <div className="flex flex-col sm:flex-row gap-2">
            <Button
              type="submit"
              disabled={isAnalyzing || !formData.subject || !formData.sender || !formData.content}
              className="flex-1"
            >
              {isAnalyzing ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <Send className="h-4 w-4 mr-2" />
                  Analyze Email
                </>
              )}
            </Button>
          </div>

          <div className="flex flex-wrap gap-2 pt-2">
            <Button type="button" variant="outline" size="sm" onClick={() => loadSampleEmail("safe")}>
              Load Safe Sample
            </Button>
            <Button type="button" variant="outline" size="sm" onClick={() => loadSampleEmail("suspicious")}>
              Load Suspicious Sample
            </Button>
            <Button type="button" variant="outline" size="sm" onClick={() => loadSampleEmail("threat")}>
              Load Threat Sample
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  )
}
