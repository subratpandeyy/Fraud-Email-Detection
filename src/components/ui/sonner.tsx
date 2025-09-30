import { Toaster as Sonner, toast } from "sonner"
import React from "react"

export const Toaster = () => {
  return (
    <Sonner
      richColors
      position="top-right"
    />
  )
}

export { toast }
