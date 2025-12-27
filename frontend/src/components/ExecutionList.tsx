import { useEffect, useState } from 'react'
import { executionsApi, ExecutionSummary } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Loading } from '@/components/ui/loading'
import { formatDistanceToNow } from 'date-fns'
import { RefreshCw, Trash2, Activity } from 'lucide-react'

interface ExecutionListProps {
  onSelectExecution: (executionId: string) => void
  selectedExecutionId?: string
  refreshTrigger?: number
}

export function ExecutionList({ 
  onSelectExecution, 
  selectedExecutionId, 
  refreshTrigger = 0
}: ExecutionListProps) {
  const [executions, setExecutions] = useState<ExecutionSummary[]>([])
  const [loading, setLoading] = useState(true)
  const [deletingId, setDeletingId] = useState<string | null>(null)

  const loadExecutions = async () => {
    try {
      setLoading(true)
      const data = await executionsApi.list()
      setExecutions(data)
    } catch (error) {
      console.error('Failed to load executions:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadExecutions()
  }, [refreshTrigger])

  const handleDelete = async (executionId: string, e: React.MouseEvent) => {
    e.stopPropagation()
    if (!confirm('Are you sure you want to delete this execution?')) return

    try {
      setDeletingId(executionId)
      await executionsApi.delete(executionId)
      await loadExecutions()
      if (selectedExecutionId === executionId) {
        onSelectExecution('')
      }
    } catch (error) {
      console.error('Failed to delete execution:', error)
      alert('Failed to delete execution')
    } finally {
      setDeletingId(null)
    }
  }

  if (loading) {
    return (
      <Card>
        <CardContent className="p-6">
          <Loading />
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className="shadow-sm">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg">Executions</CardTitle>
            <CardDescription>View execution traces</CardDescription>
          </div>
          <Button 
            onClick={loadExecutions} 
            variant="outline"
            size="icon"
            disabled={loading}
          >
            {loading ? <Loading size="sm" /> : <RefreshCw className="h-4 w-4" />}
          </Button>
        </div>
      </CardHeader>
      <CardContent className="pt-4">
        {loading && executions.length === 0 ? (
          <div className="py-8">
            <Loading />
          </div>
        ) : executions.length === 0 ? (
          <div className="text-center py-12 px-4">
            <Activity className="h-12 w-12 text-muted-foreground/30 mx-auto mb-3" />
            <p className="text-sm text-muted-foreground font-medium mb-1">No executions yet</p>
            <p className="text-xs text-muted-foreground">Run a workflow that uses X-Ray</p>
          </div>
        ) : (
          <div className="space-y-2 max-h-[calc(100vh-400px)] overflow-y-auto pr-2">
            {executions.map((execution) => (
              <div
                key={execution.execution_id}
                onClick={() => onSelectExecution(execution.execution_id)}
                className={`p-3 rounded-lg border cursor-pointer transition-all hover:shadow-sm ${
                  selectedExecutionId === execution.execution_id 
                    ? 'bg-primary/5 border-primary shadow-sm' 
                    : 'hover:bg-accent/50'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1.5">
                      <code className="text-xs font-mono bg-muted px-1.5 py-0.5 rounded text-muted-foreground">
                        {execution.execution_id.slice(0, 8)}
                      </code>
                      <span className="inline-flex items-center text-xs bg-blue-50 text-blue-700 px-1.5 py-0.5 rounded-full font-medium">
                        {execution.step_count} steps
                      </span>
                    </div>
                    <div className="text-xs text-muted-foreground space-y-0.5">
                      <div>
                        {execution.start_time
                          ? formatDistanceToNow(new Date(execution.start_time), { addSuffix: true })
                          : 'Unknown time'}
                      </div>
                      {execution.duration_seconds && (
                        <div className="font-medium">
                          ⏱️ {execution.duration_seconds.toFixed(2)}s
                        </div>
                      )}
                    </div>
                  </div>
                  <Button
                    variant="ghost"
                    size="icon"
                    className="h-8 w-8 flex-shrink-0"
                    onClick={(e) => handleDelete(execution.execution_id, e)}
                    disabled={deletingId === execution.execution_id}
                  >
                    {deletingId === execution.execution_id ? (
                      <Loading size="sm" />
                    ) : (
                      <Trash2 className="h-3.5 w-3.5" />
                    )}
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  )
}

