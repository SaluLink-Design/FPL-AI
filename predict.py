#!/usr/bin/env python3
"""
FPL AI Suggestion Generator - CLI Version
Usage: python predict.py
"""

from fpl_core import FPLPredictor

def main():
    """Main CLI function"""
    print("🔄 Fetching live FPL data and generating predictions...")
    print("📊 This may take a moment on first run...")
    print()
    
    try:
        predictor = FPLPredictor()
        predictions = predictor.generate_predictions()
        formatted_output = predictor.format_predictions(predictions)
        print(formatted_output)
        
    except Exception as e:
        print(f"❌ Error generating predictions: {str(e)}")
        print("💡 Make sure you have an internet connection to fetch FPL data.")

if __name__ == "__main__":
    main()
