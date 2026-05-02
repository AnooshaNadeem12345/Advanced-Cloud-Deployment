'use client';

import { useState, type FormEvent } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { signUp } from '@/lib/auth-client';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Spinner } from '@/components/ui/spinner';
import { ErrorMessage } from '@/components/ui/error-message';
import { useToast } from '@/components/providers/global-providers';
import type { FormErrors } from '@/types/task';

/**
 * Signup Form Component
 * 
 * Handles new user registration with name, email, and password.
 * Implements form validation, password strength checking, and error handling.
 * 
 * Features:
 * - Client-side validation
 * - Password strength indicator
 * - Loading state during submission
 * - Error display
 * - Redirect to /tasks on success
 */

interface FormData {
  name: string;
  email: string;
  password: string;
  confirmPassword: string;
}

const initialFormData: FormData = {
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
};

export function SignupForm() {
  const router = useRouter();
  const { addToast } = useToast();
  
  const [formData, setFormData] = useState<FormData>(initialFormData);
  const [errors, setErrors] = useState<FormErrors>({});
  const [isLoading, setIsLoading] = useState(false);
  const [generalError, setGeneralError] = useState<string | null>(null);

  /**
   * Calculate password strength
   */
  const getPasswordStrength = (password: string): number => {
    let strength = 0;
    
    if (password.length >= 8) strength++;
    if (password.length >= 12) strength++;
    if (/[a-z]/.test(password) && /[A-Z]/.test(password)) strength++;
    if (/\d/.test(password)) strength++;
    if (/[^a-zA-Z0-9]/.test(password)) strength++;
    
    return strength;
  };

  const passwordStrength = getPasswordStrength(formData.password);

  /**
   * Get password strength label and color
   */
  const getPasswordStrengthInfo = (): { label: string; color: string } => {
    if (passwordStrength <= 1) {
      return { label: 'Weak', color: 'bg-danger-500' };
    }
    if (passwordStrength <= 3) {
      return { label: 'Medium', color: 'bg-warning-500' };
    }
    return { label: 'Strong', color: 'bg-success-500' };
  };

  /**
   * Validate form fields
   */
  const validateForm = (): boolean => {
    const newErrors: FormErrors = {};

    // Name validation
    if (!formData.name) {
      newErrors.name = 'Name is required';
    } else if (formData.name.length < 2) {
      newErrors.name = 'Name must be at least 2 characters';
    }

    // Email validation
    if (!formData.email) {
      newErrors.email = 'Email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    // Password validation
    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password.length < 8) {
      newErrors.password = 'Password must be at least 8 characters';
    } else if (passwordStrength < 2) {
      newErrors.password = 'Password is too weak';
    }

    // Confirm password validation
    if (!formData.confirmPassword) {
      newErrors.confirmPassword = 'Please confirm your password';
    } else if (formData.password !== formData.confirmPassword) {
      newErrors.confirmPassword = 'Passwords do not match';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  /**
   * Handle input change
   */
  const handleChange = (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const { name, value } = event.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
    
    // Clear general error
    if (generalError) {
      setGeneralError(null);
    }
  };

  /**
   * Handle form submission
   */
  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setGeneralError(null);

    if (!validateForm()) {
      return;
    }

    setIsLoading(true);

    try {
      const result = await signUp({
        name: formData.name,
        email: formData.email,
        password: formData.password,
      });

      if (result.success && result.session) {
        addToast('Account created successfully!', 'success');
        router.push('/tasks');
        router.refresh();
      } else {
        setGeneralError(result.error || 'Failed to create account. Please try again.');
        addToast(result.error || 'Sign up failed', 'error');
      }
    } catch {
      setGeneralError('An unexpected error occurred. Please try again.');
      addToast('Sign up failed', 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const strengthInfo = getPasswordStrengthInfo();

  return (
    <div className="w-full">
      <div className="mb-6 text-center">
        <h1 className="text-2xl font-bold sm:text-3xl bg-gradient-to-r from-blue-400 to-blue-300 bg-clip-text text-transparent">
          Create an account
        </h1>
        <p className="mt-2 text-sm text-slate-400">
          Get started with TaskFlow
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {generalError && (
          <ErrorMessage as="div" className="mb-4">
            {generalError}
          </ErrorMessage>
        )}

        <Input
          label="Full Name"
          type="text"
          name="name"
          id="name"
          value={formData.name}
          onChange={handleChange}
          error={errors.name}
          placeholder="John Doe"
          autoComplete="name"
          required
          disabled={isLoading}
        />

        <Input
          label="Email"
          type="email"
          name="email"
          id="email"
          value={formData.email}
          onChange={handleChange}
          error={errors.email}
          placeholder="you@example.com"
          autoComplete="email"
          required
          disabled={isLoading}
        />

        <div>
          <Input
            label="Password"
            type="password"
            name="password"
            id="password"
            value={formData.password}
            onChange={handleChange}
            error={errors.password}
            placeholder="Create a strong password"
            autoComplete="new-password"
            required
            disabled={isLoading}
          />

          {formData.password && (
            <div className="mt-2">
              <div className="mb-1 flex items-center justify-between">
                <span className="text-xs text-slate-400">
                  Password strength: {strengthInfo.label}
                </span>
              </div>
              <div className="flex gap-1">
                {[1, 2, 3, 4, 5].map((level) => (
                  <div
                    key={level}
                    className={`h-1 flex-1 rounded-full transition-colors ${
                      level <= passwordStrength
                        ? strengthInfo.color
                        : 'bg-white/10'
                    }`}
                  />
                ))}
              </div>
            </div>
          )}
        </div>

        <Input
          label="Confirm Password"
          type="password"
          name="confirmPassword"
          id="confirmPassword"
          value={formData.confirmPassword}
          onChange={handleChange}
          error={errors.confirmPassword}
          placeholder="Confirm your password"
          autoComplete="new-password"
          required
          disabled={isLoading}
        />

        <div className="flex items-start">
          <input
            type="checkbox"
            name="terms"
            id="terms"
            required
            className="mt-1 h-4 w-4 rounded border-white/20 bg-white/5 text-blue-500 focus:ring-blue-500 focus:ring-offset-0"
          />
          <label htmlFor="terms" className="ml-2 text-sm text-slate-400">
            I agree to the{' '}
            <Link
              href="/terms"
              className="font-medium text-blue-400 hover:text-blue-300 transition-colors duration-200"
            >
              Terms of Service
            </Link>{' '}
            and{' '}
            <Link
              href="/privacy"
              className="font-medium text-blue-400 hover:text-blue-300 transition-colors duration-200"
            >
              Privacy Policy
            </Link>
          </label>
        </div>

        <Button
          type="submit"
          variant="primary"
          fullWidth
          loading={isLoading}
          disabled={isLoading}
          className="!bg-gradient-to-r !from-blue-600 !to-blue-500 hover:!from-blue-500 hover:!to-blue-400 !shadow-lg !shadow-blue-500/20 hover:!shadow-blue-500/40 !transition-all !duration-300"
        >
          {isLoading ? (
            <>
              <Spinner size="sm" className="mr-2" />
              Creating account...
            </>
          ) : (
            'Create account'
          )}
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-400">
        Already have an account?{' '}
        <Link
          href="/login"
          className="font-medium text-blue-400 hover:text-blue-300 transition-colors duration-200"
        >
          Sign in
        </Link>
      </p>
    </div>
  );
}

export default SignupForm;
