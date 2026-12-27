/** The icons a spec may name (`"icon": "moon"`): Lucide, one line weight, coloured by the scene. */
import {
  Activity, Apple, Award, Baby, Banknote, BedDouble, Bone, BookOpen, Brain, Calendar, Camera, Check, CircleAlert, CircleHelp, Clock3, Coffee, CreditCard, CupSoda,
  Dna, Droplet, Droplets, Dumbbell, Ear, Eye, FileText, Fish, Flame, FlaskConical, Footprints, Gift, GlassWater, Globe, GraduationCap, Hand, Handshake, Heart, HeartPulse, House,
  KeyRound, Landmark, Leaf, Lightbulb, Link, Lock, LucideIcon, MapPin, MessageCircle, Mic, MicOff, Microscope, Milk, Moon, Mountain, Newspaper, Phone, PhoneCall, Pill, Quote, Radio,
  Ruler, Scale, Search, Shield, ShieldCheck, Ship, Shirt, Skull, Smartphone, Soup, Sparkles, Star, Stethoscope, Sun, Sunrise, Syringe, Thermometer, Timer, TrendingDown,
  TrendingUp, Trophy, User, Users, Utensils, Video, Volume2, Waves, Wheat, Wind, X, Zap,
} from "lucide-react";
import React from "react";

export const ICONS: Record<string, LucideIcon> = {
  activity: Activity, alert: CircleAlert, apple: Apple, award: Award, baby: Baby, bank: Landmark, bed: BedDouble, bone: Bone, book: BookOpen, brain: Brain, calendar: Calendar,
  call: PhoneCall, camera: Camera, card: CreditCard, check: Check, clock: Clock3, coffee: Coffee, cross: X, cup: CupSoda, dna: Dna, doctor: Stethoscope, down: TrendingDown,
  drop: Droplet, drops: Droplets, ear: Ear, eye: Eye, file: FileText, fish: Fish, flame: Flame, flask: FlaskConical, food: Utensils, gift: Gift, globe: Globe, hand: Hand,
  handshake: Handshake, hat: GraduationCap, heart: Heart, home: House, idea: Lightbulb, key: KeyRound, leaf: Leaf, link: Link, lock: Lock, message: MessageCircle, mic: Mic, microscope: Microscope,
  milk: Milk, money: Banknote, moon: Moon, mountain: Mountain, mute: MicOff, news: Newspaper, phone: Phone, pill: Pill, pin: MapPin, pressure: HeartPulse, question: CircleHelp,
  quote: Quote, radio: Radio, ruler: Ruler, scale: Scale, search: Search, shield: Shield, safe: ShieldCheck, ship: Ship, shirt: Shirt, skull: Skull, smartphone: Smartphone,
  soup: Soup, spark: Sparkles, sport: Dumbbell, star: Star, steps: Footprints, sun: Sun, sunrise: Sunrise, syringe: Syringe, talk: Volume2, temperature: Thermometer, timer: Timer,
  trophy: Trophy, up: TrendingUp, user: User, users: Users, video: Video, water: GlassWater, waves: Waves, wheat: Wheat, wind: Wind, zap: Zap,
};

export const Icon: React.FC<{ name: string; size: number; color: string; stroke?: number }> = ({ name, size, color, stroke = 2.2 }) => {
  const I = ICONS[name];
  if (!I) throw new Error(`DocFilm: no icon '${name}'. Icons: ${Object.keys(ICONS).join(", ")}`);
  return <I size={size} color={color} strokeWidth={stroke} absoluteStrokeWidth={false} />;
};
