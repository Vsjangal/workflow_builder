import { useEffect, useState } from 'react'
import { executionsApi, Execution } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '@/components/ui/accordion'
import { Loading } from '@/components/ui/loading'
import { format } from 'date-fns'
import { TrendingUp, Filter, Search, Sparkles } from 'lucide-react'
import { StepVisualization } from './StepVisualization'

interface ExecutionDetailProps {
  executionId: string
}

export function ExecutionDetail({ executionId }: ExecutionDetailProps) {
  const [execution, setExecution] = useState<Execution | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadExecution = async () => {
      try {
        setLoading(true)
        const data = await executionsApi.get(executionId)
        setExecution(data)
      } catch (error) {
        console.error('Failed to load execution:', error)
      } finally {
        setLoading(false)
      }
    }

    if (executionId) {
      loadExecution()
    }
  }, [executionId])

  if (loading) {
    return (
      <Card>
        <CardContent className="p-6">
          <Loading />
        </CardContent>
      </Card>
    )
  }

  if (!execution) {
    return (
      <Card>
        <CardContent className="p-6">
          <p className="text-muted-foreground">Execution not found</p>
        </CardContent>
      </Card>
    )
  }

  const getStepIcon = (stepName: string) => {
    if (stepName.includes('keyword')) return <Sparkles className="h-4 w-4" />
    if (stepName.includes('search')) return <Search className="h-4 w-4" />
    if (stepName.includes('filter')) return <Filter className="h-4 w-4" />
    if (stepName.includes('rank')) return <TrendingUp className="h-4 w-4" />
    return null
  }

  return (
    <div className="space-y-4 animate-in fade-in slide-in-from-right-4 duration-300">
      <Card className="shadow-sm">
        <CardHeader className="bg-gradient-to-r from-slate-50 to-white">
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1">
              <CardTitle className="text-xl mb-2">Execution Details</CardTitle>
              <CardDescription className="flex items-center gap-2">
                {execution.start_time && (
                  <>
                    <span>📅</span>
                    <span>{format(new Date(execution.start_time), 'PPpp')}</span>
                  </>
                )}
              </CardDescription>
            </div>
            <div className="flex gap-2">
              <Badge variant="outline" className="bg-white">
                {execution.steps.length} steps
              </Badge>
              {execution.duration_seconds && (
                <Badge variant="outline" className="bg-white">
                  ⏱️ {execution.duration_seconds.toFixed(2)}s
                </Badge>
              )}
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-2 text-sm">
            <div>
              <span className="font-medium">Execution ID:</span>{' '}
              <code className="text-xs font-mono bg-muted px-1 py-0.5 rounded">
                {execution.execution_id}
              </code>
            </div>
            {execution.metadata && Object.keys(execution.metadata).length > 0 && (
              <div>
                <span className="font-medium">Metadata:</span>{' '}
                <pre className="text-xs bg-muted p-2 rounded mt-1 overflow-auto">
                  {JSON.stringify(execution.metadata, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      <Card className="shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg">Decision Trail</CardTitle>
          <CardDescription>Step-by-step breakdown of the execution</CardDescription>
        </CardHeader>
        <CardContent>
          <Accordion type="multiple" defaultValue={execution.steps.map((_, i) => `step-${i}`)}>
            {execution.steps.map((step, index) => (
              <AccordionItem key={index} value={`step-${index}`} className="border rounded-lg mb-2 last:mb-0">
                <AccordionTrigger className="hover:no-underline px-4 py-3">
                  <div className="flex items-center gap-3 flex-1 text-left">
                    <div className="flex items-center justify-center h-8 w-8 rounded-full bg-primary/10 flex-shrink-0">
                      {getStepIcon(step.step)}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-semibold text-sm">
                          Step {index + 1}
                        </span>
                        <span className="text-xs text-muted-foreground">•</span>
                        <span className="font-medium text-sm">
                          {step.step.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                        </span>
                      </div>
                      {step.reasoning && (
                        <div className="text-xs text-muted-foreground font-normal line-clamp-2">
                          {step.reasoning}
                        </div>
                      )}
                    </div>
                    <div className="text-xs text-muted-foreground font-mono flex-shrink-0">
                      {step.timestamp && format(new Date(step.timestamp), 'HH:mm:ss')}
                    </div>
                  </div>
                </AccordionTrigger>
                <AccordionContent className="px-4 pb-4">
                  <StepVisualization step={step} />
                </AccordionContent>
              </AccordionItem>
            ))}
          </Accordion>
        </CardContent>
      </Card>
    </div>
  )
}

