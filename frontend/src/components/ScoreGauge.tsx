import React from 'react';

interface ScoreGaugeProps {
  score: number;
  label?: string;
  sublabel?: string;
  size?: 'sm' | 'md' | 'lg';
}

export const ScoreGauge: React.FC<ScoreGaugeProps> = ({
  score,
  label,
  sublabel,
  size = 'md',
}) => {
  const normalizedScore = Math.min(100, Math.max(0, Math.round(score)));

  // SVG Gauge parameters
  const strokeWidth = size === 'sm' ? 8 : size === 'lg' ? 14 : 10;
  const radius = size === 'sm' ? 38 : size === 'lg' ? 70 : 54;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (normalizedScore / 100) * circumference;

  // Determine color based on score thresholds (Clean SaaS palette)
  const getScoreColor = (val: number) => {
    if (val >= 80) return '#10B981'; // Emerald 500
    if (val >= 60) return '#6366F1'; // Indigo 500
    if (val >= 40) return '#F59E0B'; // Amber 500
    return '#EF4444'; // Rose 500
  };

  const scoreColor = getScoreColor(normalizedScore);

  const dimension = size === 'sm' ? 100 : size === 'lg' ? 180 : 140;

  return (
    <div className="flex flex-col items-center justify-center select-none text-center">
      <div className="relative flex items-center justify-center" style={{ width: dimension, height: dimension }}>
        <svg
          className="transform -rotate-90"
          width={dimension}
          height={dimension}
          viewBox={`0 0 ${dimension} ${dimension}`}
        >
          {/* Background Track */}
          <circle
            cx={dimension / 2}
            cy={dimension / 2}
            r={radius}
            stroke="#F1F5F9"
            strokeWidth={strokeWidth}
            fill="transparent"
          />
          {/* Active Score Track */}
          <circle
            cx={dimension / 2}
            cy={dimension / 2}
            r={radius}
            stroke={scoreColor}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            fill="transparent"
            className="transition-all duration-700 ease-out"
          />
        </svg>

        {/* Center Score Text */}
        <div className="absolute flex flex-col items-center justify-center">
          <span
            className={`font-extrabold tracking-tight text-slate-900 ${
              size === 'sm' ? 'text-xl' : size === 'lg' ? 'text-4xl' : 'text-3xl'
            }`}
          >
            {normalizedScore}
          </span>
          <span className="text-[10px] uppercase font-bold text-slate-400 -mt-0.5">/100</span>
        </div>
      </div>

      {label && (
        <span
          className={`mt-2 font-bold text-slate-800 ${
            size === 'sm' ? 'text-xs' : 'text-sm'
          }`}
        >
          {label}
        </span>
      )}
      {sublabel && (
        <span className="text-[11px] text-slate-500 mt-0.5 max-w-[150px] leading-tight">
          {sublabel}
        </span>
      )}
    </div>
  );
};
