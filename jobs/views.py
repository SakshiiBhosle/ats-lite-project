from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Avg, Count, Q
from .models import Job
from .serializers import JobSerializer


class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.all()
    serializer_class = JobSerializer

    @action(detail=True, methods=['post'])
    def apply(self, request, pk=None):
        from applications.serializers import ApplicationSerializer
        job = self.get_object()
        if job.status == Job.STATUS_CLOSED:
            return Response({'error': 'This job is closed and not accepting applications.'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = ApplicationSerializer(data=request.data, context={'request': request, 'job': job})
        if serializer.is_valid():
            serializer.save(job=job)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['patch'])
    def toggle_status(self, request, pk=None):
        job = self.get_object()
        job.status = Job.STATUS_CLOSED if job.status == Job.STATUS_OPEN else Job.STATUS_OPEN
        job.save(update_fields=['status'])
        return Response(JobSerializer(job).data)

    @action(detail=True, methods=['get'])
    def candidates(self, request, pk=None):
        from applications.serializers import ApplicationSerializer
        from applications.models import Application
        job = self.get_object()

        applications = Application.objects.filter(job=job).order_by('-score')

        score_min = request.query_params.get('score_min')
        if score_min is not None:
            try:
                applications = applications.filter(score__gte=float(score_min))
            except ValueError:
                pass

        search = request.query_params.get('search')
        if search:
            applications = applications.filter(
                Q(candidate_name__icontains=search) | Q(candidate_email__icontains=search)
            )

        page = max(int(request.query_params.get('page', 1)), 1)
        page_size = min(int(request.query_params.get('page_size', 10)), 100)
        total = applications.count()
        start = (page - 1) * page_size
        paged = applications[start: start + page_size]

        serializer = ApplicationSerializer(paged, many=True, context={'request': request})
        return Response({
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': max(1, (total + page_size - 1) // page_size),
            'results': serializer.data,
        })

    @action(detail=False, methods=['get'])
    def stats(self, request):
        from applications.models import Application
        from notifications.models import Notification

        total_jobs = Job.objects.count()
        open_jobs = Job.objects.filter(status=Job.STATUS_OPEN).count()
        total_apps = Application.objects.count()
        avg_score = Application.objects.aggregate(avg=Avg('score'))['avg'] or 0
        unread = Notification.objects.filter(is_read=False).count()

        distribution = {
            '0-25': Application.objects.filter(score__lt=25).count(),
            '25-50': Application.objects.filter(score__gte=25, score__lt=50).count(),
            '50-75': Application.objects.filter(score__gte=50, score__lt=75).count(),
            '75-100': Application.objects.filter(score__gte=75).count(),
        }

        top_jobs = (
            Job.objects.annotate(app_count=Count('applications'))
            .order_by('-app_count')[:5]
        )

        return Response({
            'total_jobs': total_jobs,
            'open_jobs': open_jobs,
            'total_applications': total_apps,
            'avg_score': round(avg_score, 1),
            'unread_notifications': unread,
            'score_distribution': distribution,
            'top_jobs': [{'id': j.id, 'title': j.title, 'count': j.app_count} for j in top_jobs],
        })
