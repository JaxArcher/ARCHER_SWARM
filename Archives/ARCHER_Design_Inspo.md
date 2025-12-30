#=============================================================================================
#ARCHER Provided by Firebase Studio AI 

#package.json
#=============================================================================================
"name": "nextn",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev --turbopack",
    "genkit:dev": "genkit start -- tsx src/ai/dev.ts",
    "genkit:watch": "genkit start -- tsx --watch src/ai/dev.ts",
    "build": "NODE_ENV=production next build",
    "start": "next start",
    "lint": "next lint",
    "typecheck": "tsc --noEmit"
  },
  "dependencies": {
    "@genkit-ai/google-genai": "^1.20.0",
    "@genkit-ai/next": "^1.20.0",
    "@hookform/resolvers": "^4.1.3",
    "@radix-ui/react-accordion": "^1.2.3",
    "@radix-ui/react-alert-dialog": "^1.1.6",
    "@radix-ui/react-avatar": "^1.1.3",
    "@radix-ui/react-checkbox": "^1.1.4",
    "@radix-ui/react-collapsible": "^1.1.11",
    "@radix-ui/react-dialog": "^1.1.6",
    "@radix-ui/react-dropdown-menu": "^2.1.6",
    "@radix-ui/react-label": "^2.1.2",
    "@radix-ui/react-menubar": "^1.1.6",
    "@radix-ui/react-popover": "^1.1.6",
    "@radix-ui/react-progress": "^1.1.2",
    "@radix-ui/react-radio-group": "^1.2.3",
    "@radix-ui/react-scroll-area": "^1.2.3",
    "@radix-ui/react-select": "^2.1.6",
    "@radix-ui/react-separator": "^1.1.2",
    "@radix-ui/react-slider": "^1.2.3",
    "@radix-ui/react-slot": "^1.2.3",
    "@radix-ui/react-switch": "^1.1.3",
    "@radix-ui/react-tabs": "^1.1.3",
    "@radix-ui/react-toast": "^1.2.6",
    "@radix-ui/react-tooltip": "^1.1.8",
    "class-variance-authority": "^0.7.1",
    "clsx": "^2.1.1",
    "date-fns": "^3.6.0",
    "dotenv": "^16.5.0",
    "embla-carousel-react": "^8.6.0",
    "firebase": "^11.9.1",
    "genkit": "^1.20.0",
    "lucide-react": "^0.475.0",
    "next": "15.3.3",
    "patch-package": "^8.0.0",
    "react": "^18.3.1",
    "react-day-picker": "^8.10.1",
    "react-dom": "^18.3.1",
    "react-hook-form": "^7.54.2",
    "recharts": "^2.15.1",
    "tailwind-merge": "^3.0.1",
    "tailwindcss-animate": "^1.0.7",
    "zod": "^3.24.2"
  },
  "devDependencies": {
    "@types/node": "^20",
    "@types/react": "^18",
    "@types/react-dom": "^18",
    "genkit-cli": "^1.20.0",
    "postcss": "^8",
    "tailwindcss": "^3.4.1",
    "typescript": "^5"
  }
}




#=============================================================================================
#components/dashboard/ui/sheet
#=============================================================================================
"use client"

import * as React from "react"
import * as SheetPrimitive from "@radix-ui/react-dialog"
import { cva, type VariantProps } from "class-variance-authority"
import { X } from "lucide-react"

import { cn } from "@/lib/utils"

const Sheet = SheetPrimitive.Root

const SheetTrigger = SheetPrimitive.Trigger

const SheetClose = SheetPrimitive.Close

const SheetPortal = SheetPrimitive.Portal

const SheetOverlay = React.forwardRef<
  React.ElementRef<typeof SheetPrimitive.Overlay>,
  React.ComponentPropsWithoutRef<typeof SheetPrimitive.Overlay>
>(({ className, ...props }, ref) => (
  <SheetPrimitive.Overlay
    className={cn(
      "fixed inset-0 z-50 bg-black/80  data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0",
      className
    )}
    {...props}
    ref={ref}
  />
))
SheetOverlay.displayName = SheetPrimitive.Overlay.displayName

const sheetVariants = cva(
  "fixed z-50 gap-4 bg-background p-6 shadow-lg transition ease-in-out data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:duration-300 data-[state=open]:duration-500",
  {
    variants: {
      side: {
        top: "inset-x-0 top-0 border-b data-[state=closed]:slide-out-to-top data-[state=open]:slide-in-from-top",
        bottom:
          "inset-x-0 bottom-0 border-t data-[state=closed]:slide-out-to-bottom data-[state=open]:slide-in-from-bottom",
        left: "inset-y-0 left-0 h-full w-3/4 border-r data-[state=closed]:slide-out-to-left data-[state=open]:slide-in-from-left sm:max-w-sm",
        right:
          "inset-y-0 right-0 h-full w-3/4  border-l data-[state=closed]:slide-out-to-right data-[state=open]:slide-in-from-right sm:max-w-sm",
      },
    },
    defaultVariants: {
      side: "right",
    },
  }
)

interface SheetContentProps
  extends React.ComponentPropsWithoutRef<typeof SheetPrimitive.Content>,
    VariantProps<typeof sheetVariants> {}

const SheetContent = React.forwardRef<
  React.ElementRef<typeof SheetPrimitive.Content>,
  SheetContentProps
>(({ side = "right", className, children, ...props }, ref) => (
  <SheetPortal>
    <SheetOverlay />
    <SheetPrimitive.Content
      ref={ref}
      className={cn(sheetVariants({ side }), className)}
      {...props}
    >
      <SheetPrimitive.Title className="sr-only">Sidebar</SheetPrimitive.Title>
      <SheetPrimitive.Description className="sr-only">A list of navigation links.</SheetPrimitive.Description>
      {children}
      <SheetPrimitive.Close className="absolute right-4 top-4 rounded-sm opacity-70 ring-offset-background transition-opacity hover:opacity-100 focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:pointer-events-none data-[state=open]:bg-secondary">
        <X className="h-4 w-4" />
        <span className="sr-only">Close</span>
      </SheetPrimitive.Close>
    </SheetPrimitive.Content>
  </SheetPortal>
))
SheetContent.displayName = SheetPrimitive.Content.displayName

const SheetHeader = ({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) => (
  <div
    className={cn(
      "flex flex-col space-y-2 text-center sm:text-left",
      className
    )}
    {...props}
  />
)
SheetHeader.displayName = "SheetHeader"

const SheetFooter = ({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) => (
  <div
    className={cn(
      "flex flex-col-reverse sm:flex-row sm:justify-end sm:space-x-2",
      className
    )}
    {...props}
  />
)
SheetFooter.displayName = "SheetFooter"

const SheetTitle = React.forwardRef<
  React.ElementRef<typeof SheetPrimitive.Title>,
  React.ComponentPropsWithoutRef<typeof SheetPrimitive.Title>
>(({ className, ...props }, ref) => (
  <SheetPrimitive.Title
    ref={ref}
    className={cn("text-lg font-semibold text-foreground", className)}
    {...props}
  />
))
SheetTitle.displayName = SheetPrimitive.Title.displayName

const SheetDescription = React.forwardRef<
  React.ElementRef<typeof SheetPrimitive.Description>,
  React.ComponentPropsWithoutRef<typeof SheetPrimitive.Description>
>(({ className, ...props }, ref) => (
  <SheetPrimitive.Description
    ref={ref}
    className={cn("text-sm text-muted-foreground", className)}
    {...props}
  />
))
SheetDescription.displayName = SheetPrimitive.Description.displayName

export {
  Sheet,
  SheetPortal,
  SheetOverlay,
  SheetTrigger,
  SheetClose,
  SheetContent,
  SheetHeader,
  SheetFooter,
  SheetTitle,
  SheetDescription,
}



#=============================================================================================
#components/dashboard/security-widget
#=============================================================================================



"use client";
import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { getPersonalizedRecommendations, type RecommendationsState } from "@/lib/actions";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { BrainCircuit, Dumbbell, Leaf, LineChart, Loader2 } from "lucide-react";
import { useEffect } from "react";
import { useToast } from "@/hooks/use-toast";
import { Form, FormControl, FormField, FormItem, FormMessage, useFormField } from "../ui/form";


function SubmitButton() {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" disabled={pending}>
      {pending ? <Loader2 className="animate-spin" /> : <BrainCircuit />}
      Get Recommendations
    </Button>
  );
}

export function RecommendationsWidget() {
  const initialState: RecommendationsState = null;
  const [state, dispatch] = useActionState(getPersonalizedRecommendations, initialState);
  const { toast } = useToast();

  useEffect(() => {
    if (state?.message && state.message !== 'Success!') {
      toast({
        title: "Error",
        description: state.message,
        variant: "destructive",
      });
    }
  }, [state, toast]);

  return (
    <Card className="flex flex-col">
      <CardHeader>
        <CardTitle className="font-headline flex items-center gap-2">
            <BrainCircuit className="text-primary" /> Personalized Recommendations
        </CardTitle>
        <CardDescription>
            Input your data to receive AI-powered advice.
        </CardDescription>
      </CardHeader>
      <form action={dispatch}>
        <CardContent className="space-y-4 flex-grow">
            <div className="space-y-2">
                <Label htmlFor="habits">Habits (Nutrition & Exercise)</Label>
                <Textarea id="habits" name="habits" placeholder="e.g., Run 3 times a week, eat salads for lunch..." required />
                {state?.errors?.habits && <p className="text-sm font-medium text-destructive">{state.errors.habits[0]}</p>}
            </div>
            <div className="space-y-2">
                <Label htmlFor="marketData">Market Data</Label>
                <Textarea id="marketData" name="marketData" placeholder="e.g., S&P 500 is up 0.5%, tech stocks are volatile..." required />
                {state?.errors?.marketData && <p className="text-sm font-medium text-destructive">{state.errors.marketData[0]}</p>}
            </div>
            <div className="space-y-2">
                <Label htmlFor="portfolioAnalysis">Portfolio Analysis</Label>
                <Textarea id="portfolioAnalysis" name="portfolioAnalysis" placeholder="e.g., 60% stocks, 30% bonds, 10% cash. Heavy on tech." required />
                 {state?.errors?.portfolioAnalysis && <p className="text-sm font-medium text-destructive">{state.errors.portfolioAnalysis[0]}</p>}
            </div>
        </CardContent>
        <CardFooter className="flex justify-end">
            <SubmitButton />
        </CardFooter>
      </form>
        {state?.message === 'Success!' && (
            <CardContent className="space-y-4 border-t pt-6">
                <h3 className="font-headline text-lg font-semibold">Recommendations</h3>
                {state.nutritionAdvice && (
                    <Card className="bg-background/50">
                        <CardHeader>
                            <CardTitle className="flex items-center gap-2 text-base"><Leaf className="text-green-500" /> Nutrition Advice</CardTitle>
                        </CardHeader>
                        <CardContent><p className="text-sm text-muted-foreground">{state.nutritionAdvice}</p></CardContent>
                    </Card>
                )}
                {state.exerciseAdvice && (
                    <Card className="bg-background/50">
                        <CardHeader>
                            <CardTitle className="flex items-center gap-2 text-base"><Dumbbell className="text-blue-500" /> Exercise Advice</CardTitle>
                        </CardHeader>
                        <CardContent><p className="text-sm text-muted-foreground">{state.exerciseAdvice}</p></CardContent>
                    </Card>
                )}
                {state.financialAdvice && (
                     <Card className="bg-background/50">
                        <CardHeader>
                            <CardTitle className="flex items-center gap-2 text-base"><LineChart className="text-amber-500" /> Financial Advice</CardTitle>
                        </CardHeader>
                        <CardContent><p className="text-sm text-muted-foreground">{state.financialAdvice}</p></CardContent>
                    </Card>
                )}
            </CardContent>
        )}
    </Card>
  );
}



#=============================================================================================
#components/dashboard/communication-widget
#=============================================================================================

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Mail, MessageSquare, Calendar, Phone } from "lucide-react";

const emails = [
  { from: "Project Lead", subject: "Meeting Reminder", time: "9:00 AM" },
  { from: "GitHub", subject: "[ARCHER] New issue opened", time: "8:45 AM" },
  { from: "Marketing", subject: "Weekly Newsletter", time: "Yesterday" },
];

const messages = [
  { from: "Jane Doe", text: "Hey, are you free for lunch?", time: "11:30 AM" },
  { from: "Mom", text: "Don't forget to call!", time: "10:15 AM" },
];

const events = [
  { title: "Team Stand-up", time: "10:00 AM" },
  { title: "Design Review", time: "2:00 PM" },
];

export function CommunicationsWidget() {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="font-headline flex items-center gap-2 text-lg">
          <Phone className="text-primary" /> Communications
        </CardTitle>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="email">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="email"><Mail className="w-4 h-4 mr-1" />Email</TabsTrigger>
            <TabsTrigger value="sms"><MessageSquare className="w-4 h-4 mr-1" />SMS</TabsTrigger>
            <TabsTrigger value="calendar"><Calendar className="w-4 h-4 mr-1" />Calendar</TabsTrigger>
          </TabsList>
          <ScrollArea className="h-40 w-full mt-4">
            <TabsContent value="email" className="m-0">
                <div className="space-y-3">
                    {emails.map((email, i) => (
                        <div key={i} className="text-xs">
                            <div className="flex justify-between font-semibold">
                                <p>{email.from}</p>
                                <p className="text-muted-foreground">{email.time}</p>
                            </div>
                            <p className="text-muted-foreground truncate">{email.subject}</p>
                        </div>
                    ))}
                </div>
            </TabsContent>
            <TabsContent value="sms" className="m-0">
                 <div className="space-y-3">
                    {messages.map((msg, i) => (
                        <div key={i} className="text-xs p-2 rounded-md bg-secondary">
                            <div className="flex justify-between font-semibold">
                                <p>{msg.from}</p>
                                <p className="text-muted-foreground">{msg.time}</p>
                            </div>
                            <p className="text-muted-foreground">{msg.text}</p>
                        </div>
                    ))}
                </div>
            </TabsContent>
            <TabsContent value="calendar" className="m-0">
                <div className="space-y-3">
                    {events.map((event, i) => (
                        <div key={i} className="text-xs flex items-center gap-3">
                            <p className="font-semibold font-code">{event.time}</p>
                            <p className="text-muted-foreground">{event.title}</p>
                        </div>
                    ))}
                </div>
            </TabsContent>
          </ScrollArea>
        </Tabs>
      </CardContent>
    </Card>
  );
}



#=============================================================================================
#components/dashboard/smarthome-widget
#=============================================================================================
"use client";
import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Slider } from "@/components/ui/slider";
import { Home, Lightbulb, Thermometer, Tv2 } from "lucide-react";

export function SmartHomeWidget() {
  const [livingRoomLight, setLivingRoomLight] = useState(true);
  const [thermostat, setThermostat] = useState(21);
  const [tvOn, setTvOn] = useState(false);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="font-headline flex items-center gap-2 text-lg">
          <Home className="text-primary" /> Smart Home Control
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="flex items-center justify-between">
          <Label htmlFor="living-room-light" className="flex items-center gap-2">
            <Lightbulb className="text-yellow-400"/>
            Living Room Light
          </Label>
          <Switch
            id="living-room-light"
            checked={livingRoomLight}
            onCheckedChange={setLivingRoomLight}
          />
        </div>
        <div className="flex items-center justify-between">
          <Label htmlFor="tv-power" className="flex items-center gap-2">
            <Tv2 className="text-gray-400"/>
            Entertainment System
          </Label>
          <Switch
            id="tv-power"
            checked={tvOn}
            onCheckedChange={setTvOn}
          />
        </div>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <Label htmlFor="thermostat" className="flex items-center gap-2">
                <Thermometer className="text-red-500" />
                Thermostat
            </Label>
            <span className="font-code text-lg">{thermostat}°C</span>
          </div>
          <Slider
            id="thermostat"
            min={15}
            max={30}
            step={1}
            value={[thermostat]}
            onValueChange={(value) => setThermostat(value[0])}
          />
        </div>
      </CardContent>
    </Card>
  );
}



#=============================================================================================
#components/dashboard/system-widget
#=============================================================================================
"use client";
import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { getSystemImprovements, type SystemImprovementState } from "@/lib/actions";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Bot, Lightbulb, Loader2 } from "lucide-react";
import { useEffect } from "react";
import { useToast } from "@/hooks/use-toast";

function SubmitButton() {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" disabled={pending}>
      {pending ? <Loader2 className="animate-spin" /> : <Lightbulb />}
      Propose Improvements
    </Button>
  );
}

export function SystemWidget() {
  const initialState: SystemImprovementState = null;
  const [state, dispatch] = useActionState(getSystemImprovements, initialState);
  const { toast } = useToast();

  useEffect(() => {
    if (state?.message && state.message !== 'Success!') {
      toast({
        title: "Error",
        description: state.message,
        variant: "destructive",
      });
    }
  }, [state, toast]);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="font-headline flex items-center gap-2">
            <Bot className="text-primary" /> Continuous Improvement
        </CardTitle>
        <CardDescription>
            ARCHER's R&D agent analyzes data to propose self-improvements.
        </CardDescription>
      </CardHeader>
      <form action={dispatch}>
        <CardContent className="space-y-4">
            <div className="space-y-2">
                <Label htmlFor="nightlyReflections">Nightly Reflections</Label>
                <Textarea id="nightlyReflections" name="nightlyReflections" placeholder="e.g., User interaction latency was high during peak hours..." required />
                 {state?.errors?.nightlyReflections && <p className="text-sm font-medium text-destructive">{state.errors.nightlyReflections[0]}</p>}
            </div>
            <div className="space-y-2">
                <Label htmlFor="aiInnovations">AI Innovations Monitoring</Label>
                <Textarea id="aiInnovations" name="aiInnovations" placeholder="e.g., New efficient attention mechanism published on ArXiv..." required />
                {state?.errors?.aiInnovations && <p className="text-sm font-medium text-destructive">{state.errors.aiInnovations[0]}</p>}
            </div>
        </CardContent>
        <CardFooter className="flex justify-end">
            <SubmitButton />
        </CardFooter>
      </form>
       {state?.message === 'Success!' && (
            <CardContent className="space-y-4 border-t pt-6">
                <h3 className="font-headline text-lg font-semibold">Improvement Proposal</h3>
                {state.proposedImprovements && (
                    <div>
                        <h4 className="font-semibold text-foreground">Proposed Changes:</h4>
                        <p className="text-sm text-muted-foreground whitespace-pre-wrap font-code">{state.proposedImprovements}</p>
                    </div>
                )}
                {state.justification && (
                    <div>
                        <h4 className="font-semibold text-foreground">Justification:</h4>
                        <p className="text-sm text-muted-foreground whitespace-pre-wrap">{state.justification}</p>
                    </div>
                )}
            </CardContent>
        )}
    </Card>
  );
}



#=============================================================================================
#components/dashboard/wellness-widget
#=============================================================================================
"use client";
import { useActionState, useEffect } from "react";
import { useFormStatus } from "react-dom";
import { getProactiveWellnessCheck, type WellnessState } from "@/lib/actions";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { HeartPulse, Loader2, Sparkles } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { Input } from "../ui/input";

function SubmitButton() {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" disabled={pending} size="sm">
      {pending ? <Loader2 className="animate-spin w-4 h-4" /> : <Sparkles className="w-4 h-4" />}
      Get Check-in
    </Button>
  );
}

export function WellnessWidget() {
  const initialState: WellnessState = null;
  const [state, dispatch] = useActionState(getProactiveWellnessCheck, initialState);
  const { toast } = useToast();

  useEffect(() => {
    if (state?.message && state.message !== 'Success!') {
      toast({
        title: "Error",
        description: state.message,
        variant: "destructive",
      });
    }
  }, [state, toast]);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="font-headline flex items-center gap-2 text-lg">
            <HeartPulse className="text-primary" /> Proactive Wellness
        </CardTitle>
        <CardDescription className="text-xs">How are you feeling?</CardDescription>
      </CardHeader>
      <form action={dispatch}>
        <CardContent className="space-y-3">
            <div className="space-y-1">
                <Label htmlFor="mood">Current Mood</Label>
                <Input id="mood" name="mood" placeholder="e.g., Stressed, happy, tired..." required />
                 {state?.errors?.mood && <p className="text-xs font-medium text-destructive">{state.errors.mood[0]}</p>}
            </div>
            <div className="space-y-1">
                <Label htmlFor="behaviorPatterns">Recent Behavior</Label>
                <Textarea id="behaviorPatterns" name="behaviorPatterns" placeholder="e.g., Worked late, skipped lunch..." required rows={2} />
                {state?.errors?.behaviorPatterns && <p className="text-xs font-medium text-destructive">{state.errors.behaviorPatterns[0]}</p>}
            </div>
        </CardContent>
        <CardFooter className="flex justify-end">
            <SubmitButton />
        </CardFooter>
      </form>
      {state?.message === 'Success!' && (
          <CardContent className="border-t pt-4 space-y-2">
            {state.checkInMessage && <p className="text-sm text-foreground italic">"{state.checkInMessage}"</p>}
            {state.recommendation && <p className="text-sm text-muted-foreground"><strong className="text-foreground">Recommendation:</strong> {state.recommendation}</p>}
          </CardContent>
      )}
    </Card>
  );
}



#=============================================================================================
#components/dashboard/recommendations-widget
#=============================================================================================
"use client";
import { useFormState, useFormStatus } from "react-dom";
import { getPersonalizedRecommendations, type RecommendationsState } from "@/lib/actions";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { BrainCircuit, Dumbbell, Leaf, LineChart, Loader2 } from "lucide-react";
import { useEffect } from "react";
import { useToast } from "@/hooks/use-toast";
import { Form, FormControl, FormField, FormItem, FormMessage, useFormField } from "../ui/form";


function SubmitButton() {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" disabled={pending}>
      {pending ? <Loader2 className="animate-spin" /> : <BrainCircuit />}
      Get Recommendations
    </Button>
  );
}

export function RecommendationsWidget() {
  const initialState: RecommendationsState = null;
  const [state, dispatch] = useFormState(getPersonalizedRecommendations, initialState);
  const { toast } = useToast();

  useEffect(() => {
    if (state?.message && state.message !== 'Success!') {
      toast({
        title: "Error",
        description: state.message,
        variant: "destructive",
      });
    }
  }, [state, toast]);

  return (
    <Card className="flex flex-col">
      <CardHeader>
        <CardTitle className="font-headline flex items-center gap-2">
            <BrainCircuit className="text-primary" /> Personalized Recommendations
        </CardTitle>
        <CardDescription>
            Input your data to receive AI-powered advice.
        </CardDescription>
      </CardHeader>
      <form action={dispatch}>
        <CardContent className="space-y-4 flex-grow">
            <div className="space-y-2">
                <Label htmlFor="habits">Habits (Nutrition & Exercise)</Label>
                <Textarea id="habits" name="habits" placeholder="e.g., Run 3 times a week, eat salads for lunch..." required />
                {state?.errors?.habits && <p className="text-sm font-medium text-destructive">{state.errors.habits[0]}</p>}
            </div>
            <div className="space-y-2">
                <Label htmlFor="marketData">Market Data</Label>
                <Textarea id="marketData" name="marketData" placeholder="e.g., S&P 500 is up 0.5%, tech stocks are volatile..." required />
                {state?.errors?.marketData && <p className="text-sm font-medium text-destructive">{state.errors.marketData[0]}</p>}
            </div>
            <div className="space-y-2">
                <Label htmlFor="portfolioAnalysis">Portfolio Analysis</Label>
                <Textarea id="portfolioAnalysis" name="portfolioAnalysis" placeholder="e.g., 60% stocks, 30% bonds, 10% cash. Heavy on tech." required />
                 {state?.errors?.portfolioAnalysis && <p className="text-sm font-medium text-destructive">{state.errors.portfolioAnalysis[0]}</p>}
            </div>
        </CardContent>
        <CardFooter className="flex justify-end">
            <SubmitButton />
        </CardFooter>
      </form>
        {state?.message === 'Success!' && (
            <CardContent className="space-y-4 border-t pt-6">
                <h3 className="font-headline text-lg font-semibold">Recommendations</h3>
                {state.nutritionAdvice && (
                    <Card className="bg-background/50">
                        <CardHeader>
                            <CardTitle className="flex items-center gap-2 text-base"><Leaf className="text-green-500" /> Nutrition Advice</CardTitle>
                        </CardHeader>
                        <CardContent><p className="text-sm text-muted-foreground">{state.nutritionAdvice}</p></CardContent>
                    </Card>
                )}
                {state.exerciseAdvice && (
                    <Card className="bg-background/50">
                        <CardHeader>
                            <CardTitle className="flex items-center gap-2 text-base"><Dumbbell className="text-blue-500" /> Exercise Advice</CardTitle>
                        </CardHeader>
                        <CardContent><p className="text-sm text-muted-foreground">{state.exerciseAdvice}</p></CardContent>
                    </Card>
                )}
                {state.financialAdvice && (
                     <Card className="bg-background/50">
                        <CardHeader>
                            <CardTitle className="flex items-center gap-2 text-base"><LineChart className="text-amber-500" /> Financial Advice</CardTitle>
                        </CardHeader>
                        <CardContent><p className="text-sm text-muted-foreground">{state.financialAdvice}</p></CardContent>
                    </Card>
                )}
            </CardContent>
        )}
    </Card>
  );
}



#=============================================================================================
#components/dashboard/archer-orb
#=============================================================================================
"use client";

import { useState, useRef, useEffect, useTransition } from "react";
import { cn } from "@/lib/utils";
import { Mic, Zap, Bot, User, Loader2 } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { handleVoiceCommand, type VoiceState } from "@/lib/actions";
import { useActionState } from "react";

// SpeechRecognition might not be available on the window object on the server
let SpeechRecognition: any = null;
if (typeof window !== "undefined") {
    SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
}

export function ArcherOrb() {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState("");
  const recognition = useRef<any | null>(null);
  const { toast } = useToast();

  const initialState: VoiceState = { response: undefined, message: undefined };
  const [state, dispatch, isPending] = useActionState(handleVoiceCommand, initialState);
  const [isTransitioning, startTransition] = useTransition();

  const isProcessing = isPending || isTransitioning;

  useEffect(() => {
    if (!SpeechRecognition) {
      toast({
        title: "Browser Not Supported",
        description: "Your browser does not support the Web Speech API. Please try Chrome or Safari.",
        variant: "destructive",
      });
      return;
    }

    const r = new SpeechRecognition();
    r.continuous = false;
    r.interimResults = true;
    r.lang = "en-US";

    r.onresult = (event: any) => {
      let finalTranscript = "";
      for (let i = 0; i < event.results.length; i++) {
        if (event.results[i].isFinal) {
          finalTranscript += event.results[i][0].transcript;
        }
      }
       if (finalTranscript) {
         setTranscript(finalTranscript);
       }
    };

    r.onend = () => {
      setIsListening(false);
    };

    r.onerror = (event: any) => {
      // Don't show an error if recognition is aborted manually
      if (event.error === 'aborted') {
          return;
      }
      toast({
        title: "Speech Recognition Error",
        description: `Error: ${event.error}. Please ensure your microphone is enabled in your browser settings.`,
        variant: "destructive",
      });
      setIsListening(false);
    };
    
    recognition.current = r;
  }, [toast]);
  
   useEffect(() => {
    if (transcript && !isListening && !isProcessing) {
        startTransition(() => {
            const formData = new FormData();
            formData.append('command', transcript);
            dispatch(formData);
        });
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [transcript, isListening]);

  const handleClick = () => {
    if (isListening) {
      recognition.current?.stop();
      setIsListening(false);
    } else {
      setTranscript("");
       // Clear previous response by dispatching initial state
      startTransition(() => {
        dispatch(new FormData());
      });
      recognition.current?.start();
      setIsListening(true);
    }
  };

  const getStatusText = () => {
    if (isProcessing) return "Thinking...";
    if (isListening) return "Listening...";
    if (transcript && !state?.response) return `You said: "${transcript}"`;
    if (!state?.response) return "Click to activate";
    return "";
  };


  return (
    <div className="relative flex flex-col items-center justify-center gap-4 h-96">
      <div
        className={cn(
          "relative w-48 h-48 rounded-full flex items-center justify-center cursor-pointer group transition-all duration-300",
          (isListening || isProcessing) ? "scale-105" : "scale-100"
        )}
        onClick={handleClick}
        aria-label="Activate ARCHER"
        role="button"
      >
        {/* Core pulse */}
        <div
          className={cn(
            "absolute w-full h-full rounded-full bg-primary/20",
            (isListening || isProcessing) ? "animate-ping" : ""
          )}
        />
        
        {/* Inner glow */}
        <div className="absolute w-40 h-40 rounded-full bg-primary/50 opacity-50 blur-xl group-hover:opacity-75 transition-opacity" />
        
        {/* Main Orb */}
        <div className="w-32 h-32 rounded-full bg-gradient-to-br from-primary via-background to-accent border-2 border-primary/50 shadow-2xl shadow-primary/30 flex items-center justify-center">
          <div className="w-28 h-28 rounded-full bg-background/80 backdrop-blur-sm flex items-center justify-center">
            {isProcessing ? (
              <Loader2 className="w-12 h-12 text-accent animate-spin" />
            ) : isListening ? (
              <Zap className="w-12 h-12 text-accent animate-pulse" />
            ) : (
              <Mic className="w-12 h-12 text-primary group-hover:scale-110 transition-transform" />
            )}
          </div>
        </div>

        {/* Outer Ring 1 */}
        <div
          className={cn(
            "absolute w-56 h-56 rounded-full border-t-2 border-l-2 border-accent/50",
            (isListening || isProcessing) ? "animate-spin-slow" : "group-hover:animate-spin-slow"
          )}
          style={{ animationDirection: "reverse" }}
        />
        
        {/* Outer Ring 2 */}
        <div
          className={cn(
            "absolute w-64 h-64 rounded-full border-b-2 border-r-2 border-primary/50",
            (isListening || isProcessing) ? "animate-spin-slow" : "group-hover:animate-spin-slow"
          )}
        />
      </div>
      <p className="text-muted-foreground font-headline min-h-[20px]">
        {getStatusText()}
      </p>

      {state?.response && (
        <div className="w-full max-w-md mt-4 p-4 bg-secondary rounded-lg text-sm">
            <div className="flex items-start gap-3">
                <div className="p-2 bg-primary rounded-full">
                    <Bot className="w-4 h-4 text-primary-foreground" />
                </div>
                <div>
                    <p className="font-bold">ARCHER</p>
                    <p className="text-muted-foreground">{state.response}</p>
                </div>
            </div>
        </div>
      )}
       {state?.message && state.message !== 'Success!' && (
         <p className="text-sm font-medium text-destructive">{state.message}</p>
       )}


      <style jsx>{`
        @keyframes spin-slow {
          from {
            transform: rotate(0deg);
          }
          to {
            transform: rotate(360deg);
          }
        }
        .animate-spin-slow {
          animation: spin-slow 20s linear infinite;
        }
      `}</style>
    </div>
  );
}


#=============================================================================================
#components/dashboard/dashboard_layout
#=============================================================================================
import React, { type ReactNode } from "react";
import {
  SidebarProvider,
  Sidebar,
  SidebarHeader,
  SidebarContent,
  SidebarMenu,
  SidebarMenuItem,
  SidebarMenuButton,
  SidebarFooter,
  SidebarTrigger,
  SidebarInset,
} from "@/components/ui/sidebar";
import {
  LayoutDashboard,
  HeartPulse,
  BrainCircuit,
  Home,
  Bot,
  Shield,
} from "lucide-react";
import { ArcherLogo } from "../icons";
import { Button } from "../ui/button";

const menuItems = [
  { icon: LayoutDashboard, label: "Dashboard", href: "#" },
  { icon: HeartPulse, label: "Wellness", href: "#" },
  { icon: BrainCircuit, label: "Recommendations", href: "#" },
  { icon: Home, label: "Smart Home", href: "#" },
  { icon: Bot, label: "System", href: "#" },
  { icon: Shield, label: "Security", href: "#" },
];

export function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <SidebarProvider>
      <Sidebar>
        <SidebarHeader className="p-4">
            <div className="flex items-center gap-2">
                <ArcherLogo className="w-8 h-8 text-primary"/>
                <h1 className="font-headline text-xl font-bold">ARCHER</h1>
            </div>
        </SidebarHeader>
        <SidebarContent>
          <SidebarMenu>
            {menuItems.map((item) => (
              <SidebarMenuItem key={item.label}>
                <SidebarMenuButton
                  tooltip={{ children: item.label, side: "right" }}
                  isActive={item.label === "Dashboard"}
                >
                  <item.icon />
                  <span>{item.label}</span>
                </SidebarMenuButton>
              </SidebarMenuItem>
            ))}
          </SidebarMenu>
        </SidebarContent>
        <SidebarFooter className="p-4">
            <p className="text-xs text-muted-foreground">&copy; 2025 ARCHER System</p>
        </SidebarFooter>
      </Sidebar>
      <SidebarInset>
        <header className="flex h-14 items-center gap-4 border-b bg-card px-6">
          <SidebarTrigger />
          <h2 className="font-headline text-lg font-semibold">
            Advanced Responsive Computing Helper & Executive Resource
          </h2>
        </header>
        <main className="flex-1 p-6 md:p-8">{children}</main>
      </SidebarInset>
    </SidebarProvider>
  );
}



#=============================================================================================
#components/dashboard/icons
#=============================================================================================

import type { SVGProps } from "react";

export function ArcherLogo(props: SVGProps<SVGSVGElement>) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 256 256"
      fill="currentColor"
      {...props}
    >
      <path d="M228.43,105.48,140.43,26.41a16,16,0,0,0-24.86,0L27.57,105.48a16,16,0,0,0,0,22.28l40.23,34.84-25.5,25.5a16,16,0,0,0,0,22.62l11.31,11.32a16,16,0,0,0,22.63,0l25.5-25.5,34.84,40.23a16,16,0,0,0,22.28,0l78.92-88A16,16,0,0,0,228.43,105.48ZM184,152l-24,24-32-32,24-24ZM128,80a12,12,0,1,1-12-12A12,12,0,0,1,128,80Z"/>
    </svg>
  );
}



#=============================================================================================
#lib/actions.ts
#=============================================================================================
'use server';

import { z } from 'zod';
import { personalizedRecommendations, PersonalizedRecommendationsInput } from '@/ai/flows/personalized-recommendations';
import { proactiveWellnessCheck, ProactiveWellnessCheckInput } from '@/ai/flows/proactive-wellness-check';
import { proposeSystemImprovements, SystemImprovementInput } from '@/ai/flows/continuous-system-improvement';
import { voiceCommand, VoiceCommandInput } from '@/ai/flows/voice-command-flow';

// State types for useFormState
export type RecommendationsState = {
  message?: string;
  nutritionAdvice?: string;
  exerciseAdvice?: string;
  financialAdvice?: string;
  errors?: {
    habits?: string[];
    marketData?: string[];
    portfolioAnalysis?: string[];
  };
} | null;

export type WellnessState = {
  message?: string;
  checkInMessage?: string;
  recommendation?: string;
  errors?: {
    mood?: string[];
    behaviorPatterns?: string[];
  };
} | null;

export type SystemImprovementState = {
  message?: string;
  proposedImprovements?: string;
  justification?: string;
  errors?: {
    nightlyReflections?: string[];
    aiInnovations?: string[];
  };
} | null;

export type VoiceState = {
    message?: string;
    response?: string;
    errors?: {
        command?: string[];
    };
} | null;


const recommendationsSchema = z.object({
  habits: z.string().min(10, 'Please describe your habits in more detail.'),
  marketData: z.string().min(10, 'Please provide more market data.'),
  portfolioAnalysis: z.string().min(10, 'Please provide a more detailed portfolio analysis.'),
});

export async function getPersonalizedRecommendations(
  prevState: RecommendationsState,
  formData: FormData
): Promise<RecommendationsState> {
  const validatedFields = recommendationsSchema.safeParse({
    habits: formData.get('habits'),
    marketData: formData.get('marketData'),
    portfolioAnalysis: formData.get('portfolioAnalysis'),
  });

  if (!validatedFields.success) {
    return {
      errors: validatedFields.error.flatten().fieldErrors,
      message: 'Validation failed. Please check your inputs.',
    };
  }
  
  try {
    const result = await personalizedRecommendations(validatedFields.data as PersonalizedRecommendationsInput);
    return {
      message: 'Success!',
      ...result,
    };
  } catch (error) {
    console.error(error);
    return { message: 'An error occurred while fetching recommendations.' };
  }
}

const wellnessSchema = z.object({
  mood: z.string().min(3, 'Please describe your mood.'),
  behaviorPatterns: z.string().min(10, 'Please describe your behavior patterns in more detail.'),
});


export async function getProactiveWellnessCheck(
    prevState: WellnessState,
    formData: FormData
): Promise<WellnessState> {
  const validatedFields = wellnessSchema.safeParse({
    mood: formData.get('mood'),
    behaviorPatterns: formData.get('behaviorPatterns'),
  });

  if (!validatedFields.success) {
    return {
      errors: validatedFields.error.flatten().fieldErrors,
      message: 'Validation failed. Please check your inputs.',
    };
  }

  try {
    const result = await proactiveWellnessCheck(validatedFields.data as ProactiveWellnessCheckInput);
    return {
        message: 'Success!',
        ...result,
    };
  } catch (error) {
    console.error(error);
    return { message: 'An error occurred while fetching wellness check-in.' };
  }
}


const systemImprovementSchema = z.object({
  nightlyReflections: z.string().min(10, 'Please provide more detailed nightly reflections.'),
  aiInnovations: z.string().min(10, 'Please provide more details on AI innovations.'),
});

export async function getSystemImprovements(
    prevState: SystemImprovementState,
    formData: FormData
): Promise<SystemImprovementState> {
    const validatedFields = systemImprovementSchema.safeParse({
        nightlyReflections: formData.get('nightlyReflections'),
        aiInnovations: formData.get('aiInnovations'),
    });

    if (!validatedFields.success) {
        return {
            errors: validatedFields.error.flatten().fieldErrors,
            message: 'Validation failed. Please check your inputs.',
        };
    }

    try {
        const result = await proposeSystemImprovements(validatedFields.data as SystemImprovementInput);
        return {
            message: 'Success!',
            ...result,
        };
    } catch (error) {
        console.error(error);
        return { message: 'An error occurred while fetching system improvements.' };
    }
}

const voiceCommandSchema = z.object({
    command: z.string().min(1, 'Please say a command.'),
});

export async function handleVoiceCommand(
    prevState: VoiceState,
    formData: FormData
): Promise<VoiceState> {
    const command = formData.get('command');
    
    // If the command is empty or null, it's a reset, so return the initial state.
    if (!command) {
        return null;
    }

    const validatedFields = voiceCommandSchema.safeParse({
        command: command,
    });

    if (!validatedFields.success) {
        return {
            errors: validatedFields.error.flatten().fieldErrors,
            message: 'Validation failed. Please check your input.',
        };
    }

    try {
        const result = await voiceCommand(validatedFields.data as VoiceCommandInput);
        return {
            message: 'Success!',
            ...result,
        };
    } catch (error) {
        console.error(error);
        return { message: 'An error occurred while processing the command.' };
    }
}

#=============================================================================================
#tailwind.config.ts
#=============================================================================================
import type {Config} from 'tailwindcss';

export default {
  darkMode: ['class'],
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    container: {
      center: true,
      padding: "2rem",
      screens: {
        "2xl": "1400px",
      },
    },
    extend: {
      fontFamily: {
        body: ['Inter', 'sans-serif'],
        headline: ['Space Grotesk', 'sans-serif'],
        code: ['Source Code Pro', 'monospace'],
      },
      colors: {
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        card: {
          DEFAULT: 'hsl(var(--card))',
          foreground: 'hsl(var(--card-foreground))',
        },
        popover: {
          DEFAULT: 'hsl(var(--popover))',
          foreground: 'hsl(var(--popover-foreground))',
        },
        primary: {
          DEFAULT: 'hsl(var(--primary))',
          foreground: 'hsl(var(--primary-foreground))',
        },
        secondary: {
          DEFAULT: 'hsl(var(--secondary))',
          foreground: 'hsl(var(--secondary-foreground))',
        },
        muted: {
          DEFAULT: 'hsl(var(--muted))',
          foreground: 'hsl(var(--muted-foreground))',
        },
        accent: {
          DEFAULT: 'hsl(var(--accent))',
          foreground: 'hsl(var(--accent-foreground))',
        },
        destructive: {
          DEFAULT: 'hsl(var(--destructive))',
          foreground: 'hsl(var(--destructive-foreground))',
        },
        border: 'hsl(var(--border))',
        input: 'hsl(var(--input))',
        ring: 'hsl(var(--ring))',
        chart: {
          '1': 'hsl(var(--chart-1))',
          '2': 'hsl(var(--chart-2))',
          '3': 'hsl(var(--chart-3))',
          '4': 'hsl(var(--chart-4))',
          '5': 'hsl(var(--chart-5))',
        },
        sidebar: {
          DEFAULT: 'hsl(var(--sidebar-background))',
          foreground: 'hsl(var(--sidebar-foreground))',
          primary: 'hsl(var(--sidebar-primary))',
          'primary-foreground': 'hsl(var(--sidebar-primary-foreground))',
          accent: 'hsl(var(--sidebar-accent))',
          'accent-foreground': 'hsl(var(--sidebar-accent-foreground))',
          border: 'hsl(var(--sidebar-border))',
          ring: 'hsl(var(--sidebar-ring))',
        },
      },
      borderRadius: {
        lg: 'var(--radius)',
        md: 'calc(var(--radius) - 2px)',
        sm: 'calc(var(--radius) - 4px)',
      },
      keyframes: {
        'accordion-down': {
          from: {
            height: '0',
          },
          to: {
            height: 'var(--radix-accordion-content-height)',
          },
        },
        'accordion-up': {
          from: {
            height: 'var(--radix-accordion-content-height)',
          },
          to: {
            height: '0',
          },
        },
      },
      animation: {
        'accordion-down': 'accordion-down 0.2s ease-out',
        'accordion-up': 'accordion-up 0.2s ease-out',
      },
    },
  },
  plugins: [require('tailwindcss-animate')],
} satisfies Config;







#=============================================================================================
#app/page
#=============================================================================================
import { DashboardLayout } from "@/components/dashboard/dashboard-layout";
import { ArcherOrb } from "@/components/dashboard/archer-orb";
import { WellnessWidget } from "@/components/dashboard/wellness-widget";
import { RecommendationsWidget } from "@/components/dashboard/recommendations-widget";
import { SystemWidget } from "@/components/dashboard/system-widget";
import { SmartHomeWidget } from "@/components/dashboard/smarthome-widget";
import { CommunicationsWidget } from "@/components/dashboard/communications-widget";
import { SecurityWidget } from "@/components/dashboard/security-widget";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Bot, Lightbulb } from "lucide-react";

export default function Home() {
  return (
    <DashboardLayout>
      <div className="flex flex-col gap-8">
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle className="font-headline text-2xl flex items-center gap-2">
                <Bot className="w-6 h-6 text-primary" />
                ARCHER Control
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ArcherOrb />
            </CardContent>
          </Card>
          <div className="flex flex-col gap-8">
            <WellnessWidget />
            <SecurityWidget />
          </div>
        </div>

        <div className="grid grid-cols-1 gap-8 md:grid-cols-2 xl:grid-cols-3">
          <RecommendationsWidget />
          <SystemWidget />
          <div className="flex flex-col gap-8">
             <SmartHomeWidget />
             <CommunicationsWidget />
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}




#=============================================================================================
#app/layout
#=============================================================================================
import type { Metadata } from 'next';
import './globals.css';
import { Toaster } from "@/components/ui/toaster";

export const metadata: Metadata = {
  title: 'ARCHER System',
  description: 'Advanced Responsive Computing Helper & Executive Resource',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;700&family=Source+Code+Pro:wght@400;500&display=swap" rel="stylesheet" />
      </head>
      <body className="font-body antialiased">
          {children}
          <Toaster />
      </body>
    </html>
  );
}




#=============================================================================================
#.env
#=============================================================================================





#=============================================================================================
#ai/dev
#=============================================================================================
import { config } from 'dotenv';
config();

import '@/ai/flows/personalized-recommendations.ts';
import '@/ai/flows/proactive-wellness-check.ts';
import '@/ai/flows/continuous-system-improvement.ts';
import '@/ai/flows/voice-command-flow.ts';




#=============================================================================================
#ai/genkit
#=============================================================================================
import {genkit} from 'genkit';
import {googleAI} from '@genkit-ai/google-genai';

export const ai = genkit({
  plugins: [googleAI()],
  model: 'googleai/gemini-2.5-flash',
});


#=============================================================================================
#ai/flows/continuous-system-improvements
#=============================================================================================

'use server';

/**
 * @fileOverview An AI agent to continuously learn and propose system improvements for ARCHER.
 *
 * - proposeSystemImprovements - A function that proposes system improvements based on nightly reflections and monitoring of AI innovations.
 * - SystemImprovementInput - The input type for the proposeSystemImprovements function.
 * - SystemImprovementOutput - The return type for the proposeSystemImprovements function.
 */

import {ai} from '@/ai/genkit';
import {z} from 'genkit';

const SystemImprovementInputSchema = z.object({
  nightlyReflections: z
    .string()
    .describe('Summary of nightly reflections on system performance.'),
  aiInnovations: z
    .string()
    .describe('Summary of recent AI innovations and trends.'),
});
export type SystemImprovementInput = z.infer<typeof SystemImprovementInputSchema>;

const SystemImprovementOutputSchema = z.object({
  proposedImprovements: z
    .string()
    .describe('Detailed suggestions for system enhancements and optimizations.'),
  justification: z
    .string()
    .describe('Explanation of why the proposed improvements are beneficial.'),
});
export type SystemImprovementOutput = z.infer<typeof SystemImprovementOutputSchema>;

export async function proposeSystemImprovements(
  input: SystemImprovementInput
): Promise<SystemImprovementOutput> {
  return continuousSystemImprovementFlow(input);
}

const systemImprovementPrompt = ai.definePrompt({
  name: 'systemImprovementPrompt',
  input: {schema: SystemImprovementInputSchema},
  output: {schema: SystemImprovementOutputSchema},
  prompt: `You are an AI R&D Engineer tasked with identifying opportunities to enhance the ARCHER system. Review the following information and propose concrete system improvements.

Nightly Reflections: {{{nightlyReflections}}}
AI Innovations: {{{aiInnovations}}}

Focus on enhancements that improve performance, security, privacy, and user experience. Provide a clear justification for each proposed improvement.
`,
});

const continuousSystemImprovementFlow = ai.defineFlow(
  {
    name: 'continuousSystemImprovementFlow',
    inputSchema: SystemImprovementInputSchema,
    outputSchema: SystemImprovementOutputSchema,
  },
  async input => {
    const {output} = await systemImprovementPrompt(input);
    return output!;
  }
);




#=============================================================================================
#ai/flows/proactive-wellness-checks
#=============================================================================================
'use server';
/**
 * @fileOverview Proactive wellness check-in flow for ARCHER, providing supportive engagement based on mood and behavior patterns.
 *
 * - proactiveWellnessCheck - A function that initiates a proactive wellness check.
 * - ProactiveWellnessCheckInput - The input type for the proactiveWellnessCheck function.
 * - ProactiveWellnessCheckOutput - The return type for the proactiveWellnessCheck function.
 */

import {ai} from '@/ai/genkit';
import {z} from 'genkit';

const ProactiveWellnessCheckInputSchema = z.object({
  mood: z.string().describe('The current mood of the user.'),
  behaviorPatterns: z
    .string()
    .describe('Description of recent user behavior patterns.'),
});
export type ProactiveWellnessCheckInput = z.infer<
  typeof ProactiveWellnessCheckInputSchema
>;

const ProactiveWellnessCheckOutputSchema = z.object({
  checkInMessage: z
    .string()
    .describe('A supportive and encouraging check-in message for the user.'),
  recommendation: z.string().describe('A personalized recommendation to improve well-being.'),
});
export type ProactiveWellnessCheckOutput = z.infer<
  typeof ProactiveWellnessCheckOutputSchema
>;

export async function proactiveWellnessCheck(
  input: ProactiveWellnessCheckInput
): Promise<ProactiveWellnessCheckOutput> {
  return proactiveWellnessCheckFlow(input);
}

const proactiveWellnessCheckPrompt = ai.definePrompt({
  name: 'proactiveWellnessCheckPrompt',
  input: {schema: ProactiveWellnessCheckInputSchema},
  output: {schema: ProactiveWellnessCheckOutputSchema},
  prompt: `You are ARCHER, an AI assistant designed to proactively support the user's well-being.\
  Based on the user's current mood and recent behavior patterns, provide a supportive check-in message and a personalized recommendation to improve their well-being.\

  Current Mood: {{{mood}}}
  Behavior Patterns: {{{behaviorPatterns}}}

  Respond in a supportive, encouraging and helpful manner.
`,
});

const proactiveWellnessCheckFlow = ai.defineFlow(
  {
    name: 'proactiveWellnessCheckFlow',
    inputSchema: ProactiveWellnessCheckInputSchema,
    outputSchema: ProactiveWellnessCheckOutputSchema,
  },
  async input => {
    const {output} = await proactiveWellnessCheckPrompt(input);
    return output!;
  }
);

#=============================================================================================
#ai/flows/personalized-recommendations
#=============================================================================================
'use server';

/**
 * @fileOverview This file defines the personalized recommendations flow for the ARCHER system.
 *
 * - personalizedRecommendations - A function that provides personalized nutrition, exercise, and financial advice.
 * - PersonalizedRecommendationsInput - The input type for the personalizedRecommendations function.
 * - PersonalizedRecommendationsOutput - The return type for the personalizedRecommendations function.
 */

import {ai} from '@/ai/genkit';
import {z} from 'genkit';

// Define the input schema
const PersonalizedRecommendationsInputSchema = z.object({
  habits: z.string().describe('User habits data, including nutrition and exercise.'),
  marketData: z.string().describe('Real-time market data.'),
  portfolioAnalysis: z.string().describe('User portfolio analysis.'),
});
export type PersonalizedRecommendationsInput = z.infer<typeof PersonalizedRecommendationsInputSchema>;

// Define the output schema
const PersonalizedRecommendationsOutputSchema = z.object({
  nutritionAdvice: z.string().describe('Personalized nutrition advice.'),
  exerciseAdvice: z.string().describe('Personalized exercise advice.'),
  financialAdvice: z.string().describe('Personalized financial advice.'),
});
export type PersonalizedRecommendationsOutput = z.infer<typeof PersonalizedRecommendationsOutputSchema>;

// Define the tool schemas
const getNutritionAdvice = ai.defineTool({
  name: 'getNutritionAdvice',
  description: 'Returns personalized nutrition advice based on user habits.',
  inputSchema: z.object({
    habits: z.string().describe('User habits data, including nutrition.'),
  }),
  outputSchema: z.string(),
}, async (input) => {
  // TODO: Implement the actual logic to fetch nutrition advice
  return `Based on your habits: ${input.habits}, you should eat more greens`;
});

const getExerciseAdvice = ai.defineTool({
  name: 'getExerciseAdvice',
  description: 'Returns personalized exercise advice based on user habits.',
  inputSchema: z.object({
    habits: z.string().describe('User habits data, including exercise.'),
  }),
  outputSchema: z.string(),
}, async (input) => {
  // TODO: Implement the actual logic to fetch exercise advice
  return `Based on your habits: ${input.habits}, you should exercise more.`;
});

const getFinancialAdvice = ai.defineTool({
  name: 'getFinancialAdvice',
  description: 'Returns personalized financial advice based on market data and portfolio analysis.',
  inputSchema: z.object({
    marketData: z.string().describe('Real-time market data.'),
    portfolioAnalysis: z.string().describe('User portfolio analysis.'),
  }),
  outputSchema: z.string(),
}, async (input) => {
  // TODO: Implement the actual logic to fetch financial advice
  return `Based on market data: ${input.marketData} and your portfolio analysis: ${input.portfolioAnalysis}, consider diversifying your investments.`;
});

// Define the prompt
const personalizedRecommendationsPrompt = ai.definePrompt({
  name: 'personalizedRecommendationsPrompt',
  input: {schema: PersonalizedRecommendationsInputSchema},
  output: {schema: PersonalizedRecommendationsOutputSchema},
  tools: [getNutritionAdvice, getExerciseAdvice, getFinancialAdvice],
  prompt: `You are an AI assistant providing personalized recommendations based on user data.

   habits: {{{habits}}}
   marketData: {{{marketData}}}
   portfolioAnalysis: {{{portfolioAnalysis}}}

  Based on this information, provide personalized nutrition, exercise, and financial advice.

  {{#tool_use 'getNutritionAdvice'}} {{habits}} {{/tool_use}}
  {{#tool_use 'getExerciseAdvice'}} {{habits}} {{/tool_use}}
  {{#tool_use 'getFinancialAdvice'}} {{marketData}} {{portfolioAnalysis}} {{/tool_use}}
  `,
});

// Define the flow
const personalizedRecommendationsFlow = ai.defineFlow(
  {
    name: 'personalizedRecommendationsFlow',
    inputSchema: PersonalizedRecommendationsInputSchema,
    outputSchema: PersonalizedRecommendationsOutputSchema,
  },
  async input => {
    const {output} = await personalizedRecommendationsPrompt(input);
    return output!;
  }
);

/**
 * Provides personalized nutrition, exercise, and financial advice.
 * @param input - The input containing user habits, market data, and portfolio analysis.
 * @returns A promise that resolves to the personalized recommendations output.
 */
export async function personalizedRecommendations(input: PersonalizedRecommendationsInput): Promise<PersonalizedRecommendationsOutput> {
  return personalizedRecommendationsFlow(input);
}



#=============================================================================================
#ai/flows/voice-command-flow
#=============================================================================================


'use server';
/**
 * @fileOverview A flow to handle voice commands for the ARCHER system.
 *
 * - voiceCommand - A function that interprets a voice command and returns a response.
 * - VoiceCommandInput - The input type for the voiceCommand function.
 * - VoiceCommandOutput - The return type for the voiceCommand function.
 */

import {ai} from '@/ai/genkit';
import {z} from 'genkit';

const VoiceCommandInputSchema = z.object({
  command: z.string().describe('The voice command from the user.'),
});
export type VoiceCommandInput = z.infer<typeof VoiceCommandInputSchema>;

const VoiceCommandOutputSchema = z.object({
  response: z
    .string()
    .describe('The response to the user\'s voice command.'),
});
export type VoiceCommandOutput = z.infer<typeof VoiceCommandOutputSchema>;

export async function voiceCommand(
  input: VoiceCommandInput
): Promise<VoiceCommandOutput> {
  return voiceCommandFlow(input);
}

const voiceCommandPrompt = ai.definePrompt({
  name: 'voiceCommandPrompt',
  input: {schema: VoiceCommandInputSchema},
  output: {schema: VoiceCommandOutputSchema},
  prompt: `You are ARCHER, an AI assistant. You have received a voice command. Respond concisely and helpfully.

Command: {{{command}}}
`,
});

const voiceCommandFlow = ai.defineFlow(
  {
    name: 'voiceCommandFlow',
    inputSchema: VoiceCommandInputSchema,
    outputSchema: VoiceCommandOutputSchema,
  },
  async input => {
    const {output} = await voiceCommandPrompt(input);
    return output!;
  }
);


#=============================================================================================
#blueprint
#=============================================================================================
# **App Name**: ARCHER System

## Core Features:

- Voice-Controlled Assistance: Enable hands-free operation and voice-activated control with wake word detection.
- Proactive Engagement: Provide proactive check-ins and supportive engagement based on user mood and behavior patterns.
- Personalized Recommendations: Offer personalized nutrition, exercise and financial advice based on tracked habits, market data, and portfolio analysis. The agent should have the capability to use tools and reasoning to dynamically change how advice is presented and which piece of information to include
- Smart Home Control: Integrate with Home Assistant to allow voice commands for controlling lights, thermostats, and other smart home devices.
- Continuous Learning: Implement a continuous learning system to synthesize knowledge and propose system improvements based on nightly reflections and monitoring of AI innovations.
- Secure Local Processing: Ensure 100% local processing of data with no external cloud dependencies, combined with voice authentication for sensitive actions.
- Communication Management: Integrate email, SMS, and calendar functionalities with proactive alerts for efficient communication management.

## Style Guidelines:

- Primary color: Dark purple (#483D8B) to evoke a sense of intelligence and sophistication.
- Background color: Dark gray (#282828) to provide a high contrast, easy-on-the-eyes backdrop, as a dark color scheme is appropriate for something with an informational feel
- Accent color: Deep blue (#3B7A57) to complement the primary color and create a visually appealing interface. The chosen hue is analogous to the purple.
- Headline font: 'Space Grotesk', sans-serif. For a computerized, techy, scientific feel, use Inter for the body text.
- Body font: 'Inter', sans-serif
- Code font: 'Source Code Pro' for displaying code snippets.
- Use minimalistic icons with a futuristic style to represent different functions and features within the ARCHER system.
- Design a clean and intuitive layout with a 3D orb visualization and dynamic themes for enhanced user experience.
- Incorporate subtle animations to provide feedback and enhance the interactive elements of the ARCHER system.
