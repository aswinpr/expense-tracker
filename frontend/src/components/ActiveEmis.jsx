import { useState } from "react";
import { formatINR } from "../utils/currency";

export default function ActiveEmis({ emis = [], onPayInstallment }) {
    const [expandedIds, setExpandedIds] = useState(new Set());

    if (!emis || emis.length === 0) {
        return null;
    }

    const toggleExpand = (id) => {
        setExpandedIds((prev) => {
            const next = new Set(prev);
            if (next.has(id))
                next.delete(id);
            else
                next.add(id);
            return next;
        });
    };

    return (<section className="space-y-3">
      <div>
        <h2 className="text-base font-bold text-slate-900">Active EMIs</h2>
        <p className="text-xs text-slate-500">
          Track monthly installments, remaining blocked principal, and pay due EMIs
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {emis.map((plan) => {
            const isExpanded = expandedIds.has(plan.id);
            const pct = plan.tenure_months > 0
                ? Math.round((plan.paid_count / plan.tenure_months) * 100)
                : 0;
            const isCompleted = plan.status === "completed";

            return (<div key={plan.id} className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="text-sm font-bold text-slate-900">
                      {plan.title || plan.account_name}
                    </h3>
                    <span className={`rounded px-1.5 py-0.5 text-[10px] font-semibold ${isCompleted
                ? "bg-emerald-100 text-emerald-700"
                : "bg-indigo-100 text-indigo-700"}`}>
                      {isCompleted ? "Completed" : "Active"}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">
                    {plan.account_name} · Original: {formatINR(plan.principal_amount)}
                    {Number(plan.interest_rate) === 0 ? " · No-Cost EMI" : ` · ${plan.interest_rate}% p.a.`}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-bold text-slate-900">
                    {formatINR(plan.monthly_emi)}<span className="text-[11px] font-normal text-slate-500">/mo</span>
                  </p>
                  <p className="text-[11px] text-slate-500">
                    {plan.paid_count} / {plan.tenure_months} paid
                  </p>
                </div>
              </div>

              <div className="h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
                <div className={`h-full transition-all ${isCompleted ? "bg-emerald-500" : "bg-indigo-600"}`} style={{ width: `${pct}%` }}/>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <div className="text-slate-600">
                  Remaining Principal:{" "}
                  <span className="font-semibold text-slate-900">
                    {formatINR(plan.remaining_principal)}
                  </span>
                  {plan.next_due_date && (<span className="ml-2 text-slate-500">
                      · Next Due: <span className="font-medium text-slate-700">{plan.next_due_date}</span>
                    </span>)}
                </div>
                <div className="flex items-center gap-2">
                  <button type="button" onClick={() => toggleExpand(plan.id)} className="text-xs font-medium text-slate-600 hover:text-slate-900">
                    {isExpanded ? "Hide Schedule" : "Schedule"}
                  </button>
                  {!isCompleted && (<button type="button" onClick={() => onPayInstallment(plan, null)} className="rounded-lg bg-indigo-600 px-3 py-1 text-xs font-semibold text-white hover:bg-indigo-700">
                      Pay EMI
                    </button>)}
                </div>
              </div>

              {isExpanded && (<div className="overflow-x-auto border-t border-slate-100 pt-2">
                  <table className="min-w-full text-left text-[11px]">
                    <thead>
                      <tr className="text-slate-500 border-b border-slate-100">
                        <th className="py-1.5 pr-2">#</th>
                        <th className="py-1.5 pr-2">Due Date</th>
                        <th className="py-1.5 pr-2 text-right">Principal</th>
                        <th className="py-1.5 pr-2 text-right">Int/Fee</th>
                        <th className="py-1.5 pr-2 text-right">Total</th>
                        <th className="py-1.5 text-right">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {plan.installments.map((inst) => {
                    const intFee = Number(inst.interest_component) + Number(inst.fee_component);
                    return (<tr key={inst.id}>
                            <td className="py-1.5 pr-2 font-medium text-slate-700">
                              {inst.installment_number}
                            </td>
                            <td className="py-1.5 pr-2 text-slate-600">{inst.due_date}</td>
                            <td className="py-1.5 pr-2 text-right text-slate-700">
                              {formatINR(inst.principal_component)}
                            </td>
                            <td className="py-1.5 pr-2 text-right text-slate-500">
                              {formatINR(intFee)}
                            </td>
                            <td className="py-1.5 pr-2 text-right font-semibold text-slate-900">
                              {formatINR(inst.total_amount)}
                            </td>
                            <td className="py-1.5 text-right">
                              {inst.is_paid ? (<span className="inline-block rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-medium text-emerald-700">
                                  Paid {inst.paid_date ? `(${inst.paid_date})` : ""}
                                </span>) : (<button type="button" onClick={() => onPayInstallment(plan, inst)} className="text-[10px] font-semibold text-indigo-600 hover:underline">
                                  Upcoming · Pay
                                </button>)}
                            </td>
                          </tr>);
                })}
                    </tbody>
                  </table>
                </div>)}
            </div>);
        })}
      </div>
    </section>);
}
