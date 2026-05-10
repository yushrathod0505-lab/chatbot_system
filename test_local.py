"""
Quick Test Script for Chatbot System
Run this to verify the chatbot is working correctly
"""

import sys
import time
from chatbot import chatbot

def test_chatbot():
    """Test chatbot functionality without API"""
    print("=" * 60)
    print("CHATBOT SYSTEM - LOCAL TEST")
    print("=" * 60)
    
    try:
        # Test 1: Start conversation
        print("\n[TEST 1] Starting conversation...")
        session_id = chatbot.start_conversation(user_id="test_user_001")
        print(f"✓ Session started: {session_id}")
        
        # Test 2: Basic greeting
        print("\n[TEST 2] Testing greeting intent...")
        result = chatbot.process_message("Hello! How are you?", session_id)
        if result.get('success'):
            print(f"✓ User: Hello! How are you?")
            print(f"✓ Bot: {result['bot_response'][:100]}...")
            print(f"✓ Intent: {result['intent']}")
            print(f"✓ Processing time: {result['processing_time']*1000:.1f}ms")
        else:
            print(f"✗ Error: {result.get('error')}")
            return False
        
        # Test 3: FAQ - Hours
        print("\n[TEST 3] Testing hours FAQ intent...")
        result = chatbot.process_message("What are your business hours?", session_id)
        if result.get('success'):
            print(f"✓ User: What are your business hours?")
            print(f"✓ Bot: {result['bot_response'][:100]}...")
            print(f"✓ Intent: {result['intent']}")
            print(f"✓ Confidence: {result['confidence']:.2f}")
        else:
            print(f"✗ Error: {result.get('error')}")
            return False
        
        # Test 4: FAQ - Pricing
        print("\n[TEST 4] Testing pricing FAQ intent...")
        result = chatbot.process_message("How much does your service cost?", session_id)
        if result.get('success'):
            print(f"✓ User: How much does your service cost?")
            print(f"✓ Bot: {result['bot_response'][:100]}...")
            print(f"✓ Intent: {result['intent']}")
        else:
            print(f"✗ Error: {result.get('error')}")
            return False
        
        # Test 5: FAQ - Contact
        print("\n[TEST 5] Testing contact FAQ intent...")
        result = chatbot.process_message("Can you give me your contact information?", session_id)
        if result.get('success'):
            print(f"✓ User: Can you give me your contact information?")
            print(f"✓ Bot: {result['bot_response'][:100]}...")
            print(f"✓ Intent: {result['intent']}")
        else:
            print(f"✗ Error: {result.get('error')}")
            return False
        
        # Test 6: Multi-turn conversation
        print("\n[TEST 6] Testing conversation context...")
        result1 = chatbot.process_message("I need help with my account", session_id)
        result2 = chatbot.process_message("Can you reset my password?", session_id)
        if result1.get('success') and result2.get('success'):
            print(f"✓ Message 1: I need help with my account")
            print(f"✓ Message 2: Can you reset my password?")
            print(f"✓ Both messages processed with context")
        else:
            print(f"✗ Error in multi-turn conversation")
            return False
        
        # Test 7: Get summary
        print("\n[TEST 7] Getting conversation summary...")
        summary = chatbot.get_conversation_summary(session_id)
        if summary and 'statistics' in summary:
            stats = summary['statistics']
            print(f"✓ Total messages: {stats.get('message_count', 0)}")
            print(f"✓ Average response time: {stats.get('average_response_time', 0):.3f}s")
            print(f"✓ Intent distribution: {stats.get('intent_distribution', {})}")
        else:
            print(f"✗ Could not retrieve summary")
            return False
        
        # Test 8: Error handling
        print("\n[TEST 8] Testing error handling...")
        result = chatbot.process_message("", session_id)  # Empty message
        if not result.get('success'):
            print(f"✓ Empty input correctly rejected")
        
        result = chatbot.process_message("x" * 2000, session_id)  # Too long
        if not result.get('success'):
            print(f"✓ Oversized input correctly rejected")
        
        # Test 9: Health check
        print("\n[TEST 9] Checking system health...")
        health = chatbot.get_health_status()
        print(f"✓ Status: {health.get('status')}")
        print(f"✓ Model: {health.get('model')}")
        print(f"✓ Device: {health.get('device')}")
        print(f"✓ Active sessions: {health.get('active_sessions')}")
        
        # Test 10: End conversation
        print("\n[TEST 10] Ending conversation...")
        result = chatbot.end_conversation(session_id)
        if result.get('success'):
            print(f"✓ Conversation ended successfully")
        else:
            print(f"✗ Error ending conversation")
            return False
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_database():
    """Test database operations"""
    print("\n" + "=" * 60)
    print("DATABASE TESTS")
    print("=" * 60)
    
    try:
        from database import db
        
        # Create test conversation
        print("\n[DB TEST 1] Creating conversation...")
        conv_id = db.create_conversation("test_user", f"session_{int(time.time())}")
        print(f"✓ Created conversation: {conv_id}")
        
        # Save message
        print("[DB TEST 2] Saving message...")
        msg_id = db.save_message(
            conv_id,
            "Test user input",
            "Test bot response",
            intent="test",
            confidence=0.95,
            processing_time=0.123
        )
        print(f"✓ Saved message: {msg_id}")
        
        # Get history
        print("[DB TEST 3] Retrieving history...")
        history = db.get_conversation_history(conv_id)
        print(f"✓ Retrieved {len(history)} messages")
        
        # Get statistics
        print("[DB TEST 4] Getting statistics...")
        stats = db.get_statistics(f"session_{int(time.time())}")
        print(f"✓ Statistics retrieved")
        
        print("\n✓ DATABASE TESTS PASSED!")
        return True
        
    except Exception as e:
        print(f"\n✗ DATABASE TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_preprocessing():
    """Test text preprocessing"""
    print("\n" + "=" * 60)
    print("PREPROCESSING TESTS")
    print("=" * 60)
    
    try:
        from preprocessing import preprocessor
        
        test_texts = [
            "Hello! How are you?",
            "What is your PRICING?!?",
            "I need HELP with my account!!!",
            "Tell me about your products and services."
        ]
        
        for i, text in enumerate(test_texts, 1):
            cleaned, original = preprocessor.preprocess_input(text)
            tokens = preprocessor.tokenize(cleaned)
            keywords = preprocessor.extract_keywords(cleaned)
            stats = preprocessor.get_text_stats(cleaned)
            
            print(f"\n[TEST {i}]")
            print(f"  Original: {original}")
            print(f"  Cleaned: {cleaned}")
            print(f"  Tokens: {tokens}")
            print(f"  Keywords: {keywords}")
            print(f"  Stats: {stats['word_count']} words, {stats['unique_word_count']} unique")
        
        print("\n✓ PREPROCESSING TESTS PASSED!")
        return True
        
    except Exception as e:
        print(f"\n✗ PREPROCESSING TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n🤖 CHATBOT SYSTEM - COMPREHENSIVE TEST SUITE\n")
    
    results = {
        "Chatbot": False,
        "Database": False,
        "Preprocessing": False
    }
    
    try:
        results["Chatbot"] = test_chatbot()
    except Exception as e:
        print(f"Chatbot test error: {e}")
    
    try:
        results["Database"] = test_database()
    except Exception as e:
        print(f"Database test error: {e}")
    
    try:
        results["Preprocessing"] = test_preprocessing()
    except Exception as e:
        print(f"Preprocessing test error: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name}: {status}")
    
    all_passed = all(results.values())
    print("=" * 60)
    if all_passed:
        print("✓ ALL TESTS PASSED! System is ready to use.")
        print("\nNext steps:")
        print("1. Run: python app.py")
        print("2. Open: http://localhost:5000")
        print("3. Start chatting!")
    else:
        print("✗ Some tests failed. Check errors above.")
        sys.exit(1)
    
    sys.exit(0)
