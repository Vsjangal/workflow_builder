import { Step } from '@/lib/api'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { CheckCircle2, XCircle } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'

interface StepVisualizationProps {
  step: Step
}

export function StepVisualization({ step }: StepVisualizationProps) {
  const renderInputOutput = () => {
    if (!step.input && !step.output) return null

    return (
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
        {step.input && Object.keys(step.input).length > 0 && (
          <Card className="shadow-sm">
            <CardHeader className="pb-2 bg-blue-50/50">
              <CardTitle className="text-sm font-semibold flex items-center gap-2">
                <span>📥</span>
                <span>Input</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-3">
              <pre className="text-xs bg-slate-50 p-3 rounded border overflow-auto max-h-64 font-mono">
                {JSON.stringify(step.input, null, 2)}
              </pre>
            </CardContent>
          </Card>
        )}
        {step.output && Object.keys(step.output).length > 0 && (
          <Card className="shadow-sm">
            <CardHeader className="pb-2 bg-green-50/50">
              <CardTitle className="text-sm font-semibold flex items-center gap-2">
                <span>📤</span>
                <span>Output</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-3">
              <pre className="text-xs bg-slate-50 p-3 rounded border overflow-auto max-h-64 font-mono">
                {JSON.stringify(step.output, null, 2)}
              </pre>
            </CardContent>
          </Card>
        )}
      </div>
    )
  }

  const renderFilters = () => {
    if (!step.filters_applied) return null

    return (
      <Card className="mb-4">
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">Filters Applied</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {Object.entries(step.filters_applied).map(([key, value]: [string, any]) => (
              <div key={key} className="flex items-start gap-2">
                <span className="font-medium text-sm min-w-[120px]">{key.replace(/_/g, ' ')}:</span>
                <div className="flex-1">
                  {typeof value === 'object' && value !== null ? (
                    <div className="text-sm">
                      {value.rule && <div className="text-muted-foreground">{value.rule}</div>}
                      {value.value !== undefined && (
                        <div>Value: <strong>{value.value}</strong></div>
                      )}
                      {value.min !== undefined && value.max !== undefined && (
                        <div>Range: <strong>${value.min} - ${value.max}</strong></div>
                      )}
                    </div>
                  ) : (
                    <span className="text-sm">{String(value)}</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    )
  }

  const renderEvaluations = () => {
    if (!step.evaluations || step.evaluations.length === 0) return null

    const passedCount = step.evaluations.filter((e: any) => e.qualified).length
    const failedCount = step.evaluations.length - passedCount

    const chartData = [
      { name: 'Passed', value: passedCount, color: '#22c55e' },
      { name: 'Failed', value: failedCount, color: '#ef4444' },
    ]

    return (
      <Card className="mb-4">
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <CardTitle className="text-sm">Candidate Evaluations</CardTitle>
            <div className="flex gap-2">
              <Badge variant="success">{passedCount} Passed</Badge>
              <Badge variant="destructive">{failedCount} Failed</Badge>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="mb-4">
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value">
                  {chartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="space-y-2 max-h-64 overflow-auto">
            {step.evaluations.map((evaluation: any, index: number) => (
              <div
                key={index}
                className={`p-3 rounded border ${
                  evaluation.qualified ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'
                }`}
              >
                <div className="flex items-start justify-between mb-2">
                  <div className="flex-1">
                    <div className="font-medium text-sm">{evaluation.title || evaluation.asin}</div>
                    {evaluation.metrics && (
                      <div className="text-xs text-muted-foreground mt-1">
                        ${evaluation.metrics.price} • {evaluation.metrics.rating}★ • {evaluation.metrics.reviews} reviews
                      </div>
                    )}
                  </div>
                  {evaluation.qualified ? (
                    <CheckCircle2 className="h-5 w-5 text-green-600" />
                  ) : (
                    <XCircle className="h-5 w-5 text-red-600" />
                  )}
                </div>
                {evaluation.filter_results && (
                  <div className="mt-2 space-y-1">
                    {Object.entries(evaluation.filter_results).map(([filterName, result]: [string, any]) => (
                      <div key={filterName} className="text-xs flex items-center gap-2">
                        {result.passed ? (
                          <CheckCircle2 className="h-3 w-3 text-green-600" />
                        ) : (
                          <XCircle className="h-3 w-3 text-red-600" />
                        )}
                        <span className={result.passed ? 'text-green-700' : 'text-red-700'}>
                          {filterName.replace(/_/g, ' ')}: {result.detail}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    )
  }

  const renderRanking = () => {
    if (!step.ranked_candidates || step.ranked_candidates.length === 0) return null

    const chartData = step.ranked_candidates.slice(0, 5).map((candidate: any) => ({
      name: candidate.title?.substring(0, 20) || candidate.asin,
      score: candidate.total_score,
    }))

    return (
      <Card className="mb-4">
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">Ranked Candidates</CardTitle>
        </CardHeader>
        <CardContent>
          {step.ranking_criteria && (
            <div className="mb-4 p-3 bg-muted rounded">
              <div className="text-xs font-medium mb-2">Ranking Criteria:</div>
              <div className="text-xs space-y-1">
                <div>Primary: <strong>{step.ranking_criteria.primary}</strong></div>
                {step.ranking_criteria.secondary && (
                  <div>Secondary: <strong>{step.ranking_criteria.secondary}</strong></div>
                )}
                {step.ranking_criteria.tertiary && (
                  <div>Tertiary: <strong>{step.ranking_criteria.tertiary}</strong></div>
                )}
              </div>
            </div>
          )}
          <div className="mb-4">
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
                <YAxis domain={[0, 1]} />
                <Tooltip />
                <Bar dataKey="score" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="space-y-2 max-h-64 overflow-auto">
            {step.ranked_candidates.map((candidate: any, index: number) => (
              <div
                key={index}
                className={`p-3 rounded border ${
                  index === 0 ? 'bg-blue-50 border-blue-200' : 'bg-muted'
                }`}
              >
                <div className="flex items-start justify-between mb-2">
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <Badge variant={index === 0 ? 'default' : 'secondary'}>
                        Rank {candidate.rank}
                      </Badge>
                      <span className="font-medium text-sm">{candidate.title || candidate.asin}</span>
                    </div>
                    {candidate.metrics && (
                      <div className="text-xs text-muted-foreground mt-1">
                        ${candidate.metrics.price} • {candidate.metrics.rating}★ • {candidate.metrics.reviews} reviews
                      </div>
                    )}
                  </div>
                  <div className="text-sm font-medium">Score: {candidate.total_score}</div>
                </div>
                {candidate.score_breakdown && (
                  <div className="mt-2 text-xs space-y-1">
                    {Object.entries(candidate.score_breakdown).map(([key, value]: [string, any]) => (
                      <div key={key} className="flex justify-between">
                        <span className="text-muted-foreground">{key.replace(/_/g, ' ')}:</span>
                        <span className="font-medium">{value}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
          {step.selection && (
            <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded">
              <div className="text-sm font-medium text-green-900 mb-1">Selected:</div>
              <div className="text-sm text-green-800">{step.selection.title || step.selection.asin}</div>
              {step.selection.reason && (
                <div className="text-xs text-green-700 mt-1">{step.selection.reason}</div>
              )}
            </div>
          )}
        </CardContent>
      </Card>
    )
  }

  const renderRiskAnalysis = () => {
    const anyStep = step as any
    if (!anyStep.patterns_analyzed && !anyStep.location_checks && !anyStep.decision_rules) return null

    return (
      <Card className="mb-4">
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">Risk Analysis</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {anyStep.patterns_analyzed && (
            <div>
              <div className="text-xs font-medium mb-2">Patterns Analyzed:</div>
              <div className="space-y-2">
                {anyStep.patterns_analyzed.map((pattern: any, idx: number) => (
                  <div key={idx} className={`p-2 rounded border text-xs ${
                    pattern.risk_level === 'high' ? 'bg-red-50 border-red-200' :
                    pattern.risk_level === 'medium' ? 'bg-yellow-50 border-yellow-200' :
                    'bg-green-50 border-green-200'
                  }`}>
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-medium">{pattern.pattern}</span>
                      <Badge variant={
                        pattern.risk_level === 'high' ? 'destructive' :
                        pattern.risk_level === 'medium' ? 'default' : 'success'
                      }>
                        {pattern.risk_level} risk
                      </Badge>
                    </div>
                    <div className="text-muted-foreground">{pattern.detail}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {anyStep.location_checks && (
            <div>
              <div className="text-xs font-medium mb-2">Location Checks:</div>
              <div className="space-y-2">
                {anyStep.location_checks.map((check: any, idx: number) => (
                  <div key={idx} className={`p-2 rounded border text-xs ${
                    check.severity === 'critical' ? 'bg-red-50 border-red-200' :
                    check.severity === 'high' ? 'bg-orange-50 border-orange-200' :
                    check.severity === 'medium' ? 'bg-yellow-50 border-yellow-200' :
                    'bg-green-50 border-green-200'
                  }`}>
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-medium">{check.check.replace(/_/g, ' ')}</span>
                      {check.flagged ? (
                        <XCircle className="h-4 w-4 text-red-600" />
                      ) : (
                        <CheckCircle2 className="h-4 w-4 text-green-600" />
                      )}
                    </div>
                    <div className="text-muted-foreground">{check.detail}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {anyStep.decision_rules && (
            <div>
              <div className="text-xs font-medium mb-2">Decision Rules:</div>
              <div className="space-y-2">
                {anyStep.decision_rules.map((rule: any, idx: number) => (
                  <div key={idx} className={`p-2 rounded border text-xs ${
                    rule.triggered ? 'bg-blue-50 border-blue-200' : 'bg-gray-50 border-gray-200'
                  }`}>
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-medium">{rule.rule.replace(/_/g, ' ')}</span>
                      <Badge variant={rule.triggered ? 'default' : 'secondary'}>
                        {rule.triggered ? 'Triggered' : 'Not Triggered'}
                      </Badge>
                    </div>
                    {rule.action && (
                      <div className="text-xs mt-1">
                        <span className="text-muted-foreground">Action: </span>
                        <span className="font-medium">{rule.action}</span>
                      </div>
                    )}
                    <div className="text-muted-foreground mt-1">{rule.detail}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    )
  }

  const renderCustomFields = () => {
    const knownFields = [
      'step', 'timestamp', 'input', 'output', 'reasoning',
      'filters_applied', 'evaluations', 'ranking_criteria', 
      'ranked_candidates', 'selection', 'patterns_analyzed',
      'location_checks', 'decision_rules'
    ]
    
    const customFields = Object.keys(step).filter(key => !knownFields.includes(key))
    
    if (customFields.length === 0) return null
    
    return (
      <Card className="mb-4">
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">Additional Data</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {customFields.map(key => {
              const value = (step as any)[key]
              const isSimple = typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean'
              
              return (
                <div key={key} className="border-b pb-2 last:border-b-0">
                  <div className="font-medium text-sm mb-1 capitalize">
                    {key.replace(/_/g, ' ')}
                  </div>
                  {isSimple ? (
                    <div className="text-sm text-muted-foreground">{String(value)}</div>
                  ) : Array.isArray(value) ? (
                    <div className="space-y-1">
                      {value.map((item, idx) => (
                        <div key={idx} className="p-2 bg-muted rounded text-xs">
                          {typeof item === 'object' ? (
                            <pre className="overflow-auto">{JSON.stringify(item, null, 2)}</pre>
                          ) : (
                            String(item)
                          )}
                        </div>
                      ))}
                    </div>
                  ) : (
                    <pre className="text-xs bg-muted p-2 rounded overflow-auto max-h-64">
                      {JSON.stringify(value, null, 2)}
                    </pre>
                  )}
                </div>
              )
            })}
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-4 pt-2">
      {step.reasoning && (
        <div className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg shadow-sm">
          <div className="text-sm font-semibold text-blue-900 mb-2 flex items-center gap-2">
            <span>💡</span>
            <span>Reasoning</span>
          </div>
          <div className="text-sm text-blue-800 leading-relaxed">{step.reasoning}</div>
        </div>
      )}
      {renderInputOutput()}
      {renderFilters()}
      {renderEvaluations()}
      {renderRanking()}
      {renderRiskAnalysis()}
      {renderCustomFields()}
    </div>
  )
}

