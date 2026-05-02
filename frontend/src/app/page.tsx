'use client';

import { useState, useEffect, useRef } from 'react';
import Link from 'next/link';

// --- Types ---
interface DemoTask {
  id: number;
  text: string;
  completed: boolean;
}

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
  delay: number;
}

interface StepCardProps {
  number: number;
  title: string;
  description: string;
  icon: React.ReactNode;
  delay: number;
}

// --- Animated Background Particles ---
function FloatingParticles() {
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none" aria-hidden="true">
      {[...Array(6)].map((_, i) => (
        <div
          key={i}
          className="absolute rounded-full bg-primary-500/10"
          style={{
            width: `${60 + i * 20}px`,
            height: `${60 + i * 20}px`,
            left: `${10 + i * 15}%`,
            top: `${20 + (i % 3) * 25}%`,
            animation: `float ${3 + i * 0.5}s ease-in-out infinite`,
            animationDelay: `${i * 0.3}s`,
          }}
        />
      ))}
    </div>
  );
}

// --- Animated Demo Task Card ---
function DemoTaskCard({
  task,
  onToggle,
  index,
}: {
  task: DemoTask;
  onToggle: (id: number) => void;
  index: number;
}) {
  return (
    <div
      role="listitem"
      className={`
        group flex items-center gap-3 px-4 py-3 sm:px-5 sm:py-4
        bg-white/5 backdrop-blur-md border border-white/10 rounded-xl
        hover:bg-white/10 hover:border-primary-400/30
        transition-all duration-300 cursor-pointer
        ${task.completed ? 'opacity-70' : ''}
      `}
      style={{
        animation: `task-enter 0.4s ease-out ${index * 0.15}s both`,
      }}
      onClick={() => onToggle(task.id)}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onToggle(task.id);
        }
      }}
      tabIndex={0}
      aria-label={`Task: ${task.text}${task.completed ? ', completed' : ''}`}
    >
      {/* Custom Checkbox */}
      <div
        className={`
          flex-shrink-0 w-6 h-6 rounded-md border-2 flex items-center justify-center
          transition-all duration-300
          ${
            task.completed
              ? 'bg-primary-500 border-primary-500 scale-110'
              : 'border-white/30 group-hover:border-primary-400'
          }
        `}
        style={task.completed ? { animation: 'check-bounce 0.3s ease-out' } : {}}
        aria-hidden="true"
      >
        {task.completed && (
          <svg
            className="w-4 h-4 text-white"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={3}
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
          </svg>
        )}
      </div>

      {/* Task Text */}
      <span
        className={`
          text-sm sm:text-base transition-all duration-300
          ${
            task.completed
              ? 'line-through text-white/40'
              : 'text-white/90 group-hover:text-white'
          }
        `}
      >
        {task.text}
      </span>

      {/* Priority Badge */}
      {!task.completed && index === 0 && (
        <span className="ml-auto text-[10px] sm:text-xs px-2 py-0.5 rounded-full bg-primary-500/20 text-primary-300 border border-primary-500/30">
          High
        </span>
      )}
    </div>
  );
}

// --- Feature Card ---
function FeatureCard({ icon, title, description, delay }: FeatureCardProps) {
  const ref = useRef<HTMLDivElement>(null);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
        }
      },
      { threshold: 0.2 }
    );

    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);

  return (
    <div
      ref={ref}
      className={`
        relative p-6 rounded-2xl
        bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md
        border border-white/10
        hover:border-primary-400/40 hover:from-white/15 hover:to-primary-900/20
        transition-all duration-500 group
      `}
      style={{
        opacity: isVisible ? 1 : 0,
        transform: isVisible ? 'translateY(0)' : 'translateY(30px)',
        transition: `opacity 0.6s ease ${delay}s, transform 0.6s ease ${delay}s`,
      }}
    >
      {/* Glow effect on hover */}
      <div
        className="absolute inset-0 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"
        style={{
          background: 'radial-gradient(circle at center, rgba(59, 130, 246, 0.15) 0%, transparent 70%)',
        }}
        aria-hidden="true"
      />

      <div className="relative z-10">
        <div className="w-12 h-12 mb-4 rounded-xl bg-primary-500/20 flex items-center justify-center text-primary-400 group-hover:text-primary-300 group-hover:scale-110 transition-all duration-300">
          {icon}
        </div>
        <h3 className="text-lg sm:text-xl font-semibold text-white mb-2">{title}</h3>
        <p className="text-sm sm:text-base text-white/60 leading-relaxed">{description}</p>
      </div>
    </div>
  );
}

// --- Step Card ---
function StepCard({ number, title, description, icon, delay }: StepCardProps) {
  const ref = useRef<HTMLDivElement>(null);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
        }
      },
      { threshold: 0.2 }
    );

    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);

  return (
    <div
      ref={ref}
      className="relative flex flex-col sm:flex-row items-center gap-4 sm:gap-6"
      style={{
        opacity: isVisible ? 1 : 0,
        transform: isVisible ? 'translateX(0)' : 'translateX(-30px)',
        transition: `opacity 0.6s ease ${delay}s, transform 0.6s ease ${delay}s`,
      }}
    >
      {/* Step Number */}
      <div className="relative flex-shrink-0">
        <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center shadow-lg shadow-primary-500/25 group-hover:scale-110 transition-transform duration-300">
          <span className="text-2xl font-bold text-white">{number}</span>
        </div>
        <div
          className="absolute -inset-2 rounded-2xl bg-primary-500/20 blur-xl"
          style={{ animation: 'glow 3s ease-in-out infinite' }}
          aria-hidden="true"
        />
      </div>

      {/* Step Content */}
      <div className="flex-1 text-center sm:text-left">
        <div className="flex items-center justify-center sm:justify-start gap-2 mb-2">
          <span className="text-primary-400">{icon}</span>
          <h3 className="text-lg sm:text-xl font-semibold text-white">{title}</h3>
        </div>
        <p className="text-sm sm:text-base text-white/60 leading-relaxed">{description}</p>
      </div>
    </div>
  );
}

// --- Main Landing Page ---
export default function LandingPage() {
  const [demoTasks, setDemoTasks] = useState<DemoTask[]>([
    { id: 1, text: 'Design new landing page', completed: false },
    { id: 2, text: 'Review pull request #42', completed: true },
    { id: 3, text: 'Update project documentation', completed: false },
    { id: 4, text: 'Deploy to production', completed: false },
  ]);

  const [heroVisible, setHeroVisible] = useState(false);
  const [ctaVisible, setCtaVisible] = useState(false);
  const heroRef = useRef<HTMLDivElement>(null);
  const ctaRef = useRef<HTMLDivElement>(null);

  // Hero entrance animation
  useEffect(() => {
    const timer = setTimeout(() => setHeroVisible(true), 100);
    return () => clearTimeout(timer);
  }, []);

  // Intersection observer for CTA section
  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setCtaVisible(true);
        }
      },
      { threshold: 0.3 }
    );

    if (ctaRef.current) observer.observe(ctaRef.current);
    return () => observer.disconnect();
  }, []);

  const toggleTask = (id: number) => {
    setDemoTasks((prev) =>
      prev.map((task) => (task.id === id ? { ...task, completed: !task.completed } : task))
    );
  };

  const completedCount = demoTasks.filter((t) => t.completed).length;
  const totalCount = demoTasks.length;

  return (
    <main className="min-h-screen bg-gradient-to-b from-gray-950 via-[#0a0f1e] to-gray-950 text-white overflow-hidden">
      {/* Animated background elements */}
      <FloatingParticles />

      {/* Gradient orbs */}
      <div
        className="fixed top-0 left-1/4 w-96 h-96 rounded-full bg-primary-600/10 blur-3xl pointer-events-none"
        style={{ animation: 'glow 4s ease-in-out infinite' }}
        aria-hidden="true"
      />
      <div
        className="fixed bottom-1/4 right-0 w-80 h-80 rounded-full bg-primary-800/15 blur-3xl pointer-events-none"
        style={{ animation: 'glow 5s ease-in-out 1s infinite' }}
        aria-hidden="true"
      />

      {/* ===== HERO SECTION ===== */}
      <section
        ref={heroRef}
        className="relative min-h-screen flex flex-col items-center justify-center px-4 sm:px-6 lg:px-8"
        aria-label="Hero"
      >
        <div
          className="text-center max-w-4xl mx-auto"
          style={{
            opacity: heroVisible ? 1 : 0,
            transform: heroVisible ? 'translateY(0)' : 'translateY(30px)',
            transition: 'opacity 0.8s ease, transform 0.8s ease',
          }}
        >
          {/* Badge */}
          <div
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary-500/10 border border-primary-500/20 mb-8"
            style={{
              opacity: heroVisible ? 1 : 0,
              transition: 'opacity 0.6s ease 0.2s',
            }}
          >
            <span className="w-2 h-2 rounded-full bg-primary-400 animate-pulse" />
            <span className="text-xs sm:text-sm text-primary-300 font-medium">
              Beautiful Task Management
            </span>
          </div>

          {/* Main Title */}
          <h1
            className="text-5xl sm:text-6xl md:text-7xl lg:text-8xl font-bold mb-6 tracking-tight"
            style={{
              background: 'linear-gradient(135deg, #60a5fa 0%, #3b82f6 30%, #ffffff 50%, #3b82f6 70%, #60a5fa 100%)',
              backgroundSize: '200% auto',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text',
              animation: heroVisible ? 'gradient-shift 4s linear infinite' : 'none',
              opacity: heroVisible ? 1 : 0,
              transition: 'opacity 0.8s ease 0.3s',
            }}
          >
            TaskFlow
          </h1>

          {/* Tagline */}
          <p
            className="text-lg sm:text-xl md:text-2xl text-white/70 mb-4 max-w-2xl mx-auto leading-relaxed"
            style={{
              opacity: heroVisible ? 1 : 0,
              transition: 'opacity 0.8s ease 0.5s',
            }}
          >
            Organize your work, track your progress, and achieve your goals — all in one beautiful
            workspace.
          </p>

          {/* Sub-tagline */}
          <p
            className="text-sm sm:text-base text-white/40 mb-10 max-w-xl mx-auto"
            style={{
              opacity: heroVisible ? 1 : 0,
              transition: 'opacity 0.8s ease 0.6s',
            }}
          >
            Built with Next.js, FastAPI, and a passion for productivity
          </p>

          {/* CTA Buttons */}
          <div
            className="flex flex-col sm:flex-row items-center justify-center gap-4"
            style={{
              opacity: heroVisible ? 1 : 0,
              transform: heroVisible ? 'translateY(0)' : 'translateY(20px)',
              transition: 'opacity 0.8s ease 0.7s, transform 0.8s ease 0.7s',
            }}
          >
            <Link
              href="/signup"
              className="
                group relative px-8 py-4 rounded-xl font-semibold text-base sm:text-lg
                bg-gradient-to-r from-primary-600 to-primary-500 text-white
                hover:from-primary-500 hover:to-primary-400
                shadow-lg shadow-primary-500/25 hover:shadow-primary-500/40
                transition-all duration-300 hover:scale-105
                focus:outline-none focus:ring-2 focus:ring-primary-400 focus:ring-offset-2 focus:ring-offset-gray-950
                min-h-[44px]
              "
              aria-label="Sign up for TaskFlow"
            >
              <span className="relative z-10 flex items-center gap-2">
                Get Started Free
                <svg
                  className="w-5 h-5 group-hover:translate-x-1 transition-transform duration-300"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={2}
                >
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                </svg>
              </span>
            </Link>

            <Link
              href="/login"
              className="
                px-8 py-4 rounded-xl font-semibold text-base sm:text-lg
                bg-white/5 backdrop-blur-md border border-white/20 text-white/90
                hover:bg-white/10 hover:border-white/30
                transition-all duration-300 hover:scale-105
                focus:outline-none focus:ring-2 focus:ring-primary-400 focus:ring-offset-2 focus:ring-offset-gray-950
                min-h-[44px]
              "
              aria-label="Log in to TaskFlow"
            >
              Sign In
            </Link>
          </div>
        </div>

        {/* Scroll indicator */}
        <div
          className="absolute bottom-8 left-1/2 -translate-x-1/2"
          style={{
            opacity: heroVisible ? 1 : 0,
            transition: 'opacity 1s ease 1.2s',
          }}
          aria-hidden="true"
        >
          <div className="w-6 h-10 rounded-full border-2 border-white/20 flex items-start justify-center p-1.5">
            <div
              className="w-1.5 h-1.5 rounded-full bg-primary-400"
              style={{ animation: 'float 2s ease-in-out infinite' }}
            />
          </div>
        </div>
      </section>

      {/* ===== INTERACTIVE DEMO SECTION ===== */}
      <section className="relative py-20 sm:py-28 px-4 sm:px-6 lg:px-8" aria-label="Interactive Demo">
        <div className="max-w-6xl mx-auto">
          {/* Section Header */}
          <div className="text-center mb-12 sm:mb-16">
            <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold text-white mb-4">
              See It In{' '}
              <span className="bg-gradient-to-r from-primary-400 to-primary-300 bg-clip-text text-transparent">
                Action
              </span>
            </h2>
            <p className="text-base sm:text-lg text-white/50 max-w-xl mx-auto">
              Click the tasks below to toggle them — experience the smooth interactions
            </p>
          </div>

          {/* Demo Container */}
          <div className="max-w-2xl mx-auto">
            {/* Glassmorphism Card */}
            <div className="relative rounded-2xl bg-white/5 backdrop-blur-xl border border-white/10 overflow-hidden shadow-2xl shadow-primary-900/20">
              {/* Header */}
              <div className="flex items-center justify-between px-5 sm:px-6 py-4 border-b border-white/10">
                <div className="flex items-center gap-3">
                  <div className="w-3 h-3 rounded-full bg-danger-500/80" />
                  <div className="w-3 h-3 rounded-full bg-yellow-500/80" />
                  <div className="w-3 h-3 rounded-full bg-success-500/80" />
                </div>
                <span className="text-xs sm:text-sm text-white/40 font-medium">My Tasks</span>
                <div className="w-16" /> {/* Spacer for centering */}
              </div>

              {/* Progress Bar */}
              <div className="px-5 sm:px-6 py-3 border-b border-white/10">
                <div className="flex items-center justify-between text-xs text-white/50 mb-2">
                  <span>Progress</span>
                  <span>
                    {completedCount}/{totalCount} completed
                  </span>
                </div>
                <div className="h-1.5 rounded-full bg-white/10 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-primary-600 to-primary-400 transition-all duration-500 ease-out"
                    style={{ width: `${(completedCount / totalCount) * 100}%` }}
                    role="progressbar"
                    aria-valuenow={completedCount}
                    aria-valuemin={0}
                    aria-valuemax={totalCount}
                    aria-label={`${completedCount} of ${totalCount} tasks completed`}
                  />
                </div>
              </div>

              {/* Task List */}
              <div className="p-4 sm:p-5 space-y-3" role="list" aria-label="Demo tasks">
                {demoTasks.map((task, index) => (
                  <DemoTaskCard
                    key={task.id}
                    task={task}
                    onToggle={toggleTask}
                    index={index}
                  />
                ))}
              </div>

              {/* Footer */}
              <div className="px-5 sm:px-6 py-3 border-t border-white/10 bg-white/5">
                <p className="text-xs text-white/30 text-center">
                  ✨ Click any task to toggle its status
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ===== FEATURES SECTION ===== */}
      <section className="relative py-20 sm:py-28 px-4 sm:px-6 lg:px-8" aria-label="Features">
        <div className="max-w-6xl mx-auto">
          {/* Section Header */}
          <div className="text-center mb-12 sm:mb-16">
            <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold text-white mb-4">
              Everything You{' '}
              <span className="bg-gradient-to-r from-primary-400 to-primary-300 bg-clip-text text-transparent">
                Need
              </span>
            </h2>
            <p className="text-base sm:text-lg text-white/50 max-w-xl mx-auto">
              Powerful features to supercharge your productivity
            </p>
          </div>

          {/* Feature Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            <FeatureCard
              icon={
                <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
                </svg>
              }
              title="Smart Task Management"
              description="Organize tasks with priorities, categories, and custom labels. Stay on top of what matters most."
              delay={0}
            />
            <FeatureCard
              icon={
                <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              }
              title="Real-time Sync"
              description="Your tasks sync instantly across all devices. Never worry about losing your data again."
              delay={0.15}
            />
            <FeatureCard
              icon={
                <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              }
              title="Progress Tracking"
              description="Visual progress bars and completion stats keep you motivated and focused on your goals."
              delay={0.3}
            />
            <FeatureCard
              icon={
                <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
              }
              title="Secure & Private"
              description="Enterprise-grade authentication keeps your data safe. Your tasks are yours alone."
              delay={0.45}
            />
            <FeatureCard
              icon={
                <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              }
              title="Quick Search"
              description="Find any task instantly with powerful search and filtering capabilities."
              delay={0.6}
            />
            <FeatureCard
              icon={
                <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z" />
                </svg>
              }
              title="Mobile First"
              description="Beautiful responsive design that works flawlessly on phones, tablets, and desktops."
              delay={0.75}
            />
          </div>
        </div>
      </section>

      {/* ===== HOW IT WORKS SECTION ===== */}
      <section
        className="relative py-20 sm:py-28 px-4 sm:px-6 lg:px-8"
        aria-label="How it works"
      >
        <div className="max-w-4xl mx-auto">
          {/* Section Header */}
          <div className="text-center mb-12 sm:mb-16">
            <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold text-white mb-4">
              How It{' '}
              <span className="bg-gradient-to-r from-primary-400 to-primary-300 bg-clip-text text-transparent">
                Works
              </span>
            </h2>
            <p className="text-base sm:text-lg text-white/50 max-w-xl mx-auto">
              Get started in three simple steps
            </p>
          </div>

          {/* Steps */}
          <div className="space-y-10 sm:space-y-14">
            <StepCard
              number={1}
              title="Create Your Account"
              description="Sign up in seconds with our streamlined registration. No credit card required to get started."
              icon={
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" />
                </svg>
              }
              delay={0}
            />
            <StepCard
              number={2}
              title="Add Your Tasks"
              description="Create tasks with titles, descriptions, priorities, and due dates. Organize them your way."
              icon={
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
                </svg>
              }
              delay={0.2}
            />
            <StepCard
              number={3}
              title="Track & Complete"
              description="Check off completed tasks, watch your progress grow, and celebrate your achievements!"
              icon={
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              }
              delay={0.4}
            />
          </div>
        </div>
      </section>

      {/* ===== CALL TO ACTION SECTION ===== */}
      <section
        ref={ctaRef}
        className="relative py-20 sm:py-28 px-4 sm:px-6 lg:px-8"
        aria-label="Call to action"
      >
        {/* Background gradient */}
        <div
          className="absolute inset-0 opacity-50"
          style={{
            background: 'radial-gradient(ellipse at center, rgba(37, 99, 235, 0.2) 0%, transparent 70%)',
          }}
          aria-hidden="true"
        />

        <div className="relative max-w-3xl mx-auto text-center">
          <div
            style={{
              opacity: ctaVisible ? 1 : 0,
              transform: ctaVisible ? 'translateY(0)' : 'translateY(30px)',
              transition: 'opacity 0.8s ease, transform 0.8s ease',
            }}
          >
            {/* Icon */}
            <div className="w-20 h-20 mx-auto mb-8 rounded-2xl bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center shadow-lg shadow-primary-500/30">
              <svg className="w-10 h-10 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>

            <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold text-white mb-6">
              Ready to Boost Your{' '}
              <span className="bg-gradient-to-r from-primary-400 to-primary-300 bg-clip-text text-transparent">
                Productivity?
              </span>
            </h2>

            <p className="text-base sm:text-lg text-white/60 mb-10 max-w-xl mx-auto leading-relaxed">
              Join thousands of users who organize their work and life with TaskFlow. Start free,
              no credit card required.
            </p>

            {/* CTA Buttons */}
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
              <Link
                href="/signup"
                className="
                  group relative px-10 py-4 rounded-xl font-semibold text-base sm:text-lg
                  bg-gradient-to-r from-primary-600 to-primary-500 text-white
                  hover:from-primary-500 hover:to-primary-400
                  shadow-lg shadow-primary-500/25 hover:shadow-primary-500/40
                  transition-all duration-300 hover:scale-105
                  focus:outline-none focus:ring-2 focus:ring-primary-400 focus:ring-offset-2 focus:ring-offset-gray-950
                  min-h-[44px]
                "
                aria-label="Sign up for TaskFlow"
              >
                <span className="relative z-10 flex items-center gap-2">
                  Create Free Account
                  <svg
                    className="w-5 h-5 group-hover:translate-x-1 transition-transform duration-300"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth={2}
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                  </svg>
                </span>
              </Link>

              <Link
                href="/login"
                className="
                  px-10 py-4 rounded-xl font-semibold text-base sm:text-lg
                  bg-white/5 backdrop-blur-md border border-white/20 text-white/90
                  hover:bg-white/10 hover:border-white/30
                  transition-all duration-300 hover:scale-105
                  focus:outline-none focus:ring-2 focus:ring-primary-400 focus:ring-offset-2 focus:ring-offset-gray-950
                  min-h-[44px]
                "
                aria-label="Log in to TaskFlow"
              >
                Already have an account? Sign In
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* ===== FOOTER ===== */}
      <footer className="relative border-t border-white/10 py-8 px-4" aria-label="Footer">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-sm text-white/40">
            © 2026 TaskFlow. Built with ❤️ for productivity.
          </p>
          <div className="flex items-center gap-6">
            <span className="text-sm text-white/30">Next.js + FastAPI</span>
            <span className="text-white/20" aria-hidden="true">|</span>
            <span className="text-sm text-white/30">Hackathon Project</span>
          </div>
        </div>
      </footer>
    </main>
  );
}
