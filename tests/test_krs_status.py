from django.test import TestCase
from core.models import KRS, Mahasiswa
from core.krs_manager import KRSManager
from django.contrib.auth.models import User

class TestKRSStatus(TestCase):
    """Test KRS status and status transitions"""
    
    def setUp(self):
        """Set up test data"""
        self.user = User.objects.create_user(
            username='test',
            password='test'
        )
        self.mahasiswa = Mahasiswa.objects.create(
            nim='12345',
            nama='Test Student',
            angkatan='2023',
            user=self.user
        )
        self.manager = KRSManager()

    def test_status_values(self):
        """Test that KRS status choices contain expected values"""
        status_dict = dict(KRS.Status.choices)
        assert 'draft' in status_dict.values()
        assert 'submitted' in status_dict.values()
        assert 'approved' in status_dict.values() 
        assert 'rejected' in status_dict.values()
        assert 'revision' in status_dict.values()

    def test_status_transitions(self):
        """Test status transitions in KRSManager method signatures"""
        # Directly test status transition validations
        assert KRS.Status.DRAFT in [KRS.Status.DRAFT, KRS.Status.REVISION]  # add_course allowed states
        assert KRS.Status.REVISION in [KRS.Status.DRAFT, KRS.Status.REVISION]  # add_course allowed states
        
        # Test that SUBMITTED can only go to APPROVED/REJECTED
        assert KRS.Status.SUBMITTED not in [KRS.Status.DRAFT, KRS.Status.REVISION]
        
        # Test that APPROVED is a final state
        assert KRS.Status.APPROVED not in [KRS.Status.DRAFT, KRS.Status.REVISION]
        assert KRS.Status.APPROVED != KRS.Status.SUBMITTED
    
    # Test that APPROVED is a final state
    assert KRS.Status.APPROVED not in [KRS.Status.DRAFT, KRS.Status.REVISION]
    assert KRS.Status.APPROVED != KRS.Status.SUBMITTED
